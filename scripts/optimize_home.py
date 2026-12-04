#!/usr/bin/env python3
"""Optimise index.html sans changer le rendu.

1. Sort les data URI image volumineux (webp/gif) vers img/inline-<sha>.<ext>.
   La reconstruction octet par octet est verifiee : la seule difference est
   le remplacement de l'URI par un chemin relatif.
2. Donne un src et des dimensions a la premiere photo du carrousel et la
   precharge, pour que le navigateur puisse la demander avant d'avoir parse
   le HTML et le script inline.

Le script est idempotent : relance sans changement, il ne fait rien.

Usage : python scripts/optimize_home.py
"""
import base64
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "index.html"

PRELOAD = '<link rel="preload" as="image" href="img/spots.jpg" fetchpriority="high">'
HERO = '<img data-photo="spots"'


def main() -> None:
    original = INDEX.read_bytes()
    text = original.decode("utf-8")
    assets = []
    changes = []

    def replace_uri(match: re.Match) -> str:
        uri = match.group(0)
        if len(uri) < 4096:
            return uri
        kind = match.group(1)
        data = base64.b64decode(uri.split(",", 1)[1], validate=True)
        digest = hashlib.sha256(data).hexdigest()
        relative = f"img/inline-{digest[:12]}.{kind}"
        target = ROOT / relative
        if target.exists() and target.read_bytes() != data:
            raise ValueError(f"Collision sur {relative}")
        target.write_bytes(data)
        assets.append(
            {
                "path": relative,
                "bytes": len(data),
                "sha256": digest,
                "uri_bytes": len(uri),
            }
        )
        return relative

    changed = re.sub(r"data:image/(webp|gif);base64,[A-Za-z0-9+/=]+", replace_uri, text)

    if assets:
        # Reconstruction exacte : prouve que seule l'URI a change.
        reconstructed = changed
        for asset in assets:
            data = (ROOT / asset["path"]).read_bytes()
            uri = (
                "data:image/"
                + Path(asset["path"]).suffix[1:]
                + ";base64,"
                + base64.b64encode(data).decode("ascii")
            )
            reconstructed = reconstructed.replace(asset["path"], uri)
        assert reconstructed.encode("utf-8") == original, "Le contenu a change au-dela des URI"
        changes.append(f"data URI externalisees: {len(assets)}")

    # Premiere photo du carrousel : src direct + dimensions + priorite haute.
    if changed.count(HERO) == 1 and 'src="img/spots.jpg"' not in changed:
        changed = re.sub(
            r'(<img data-photo="spots")',
            r'\1 src="img/spots.jpg" width="1446" height="1088" '
            'fetchpriority="high" decoding="async"',
            changed,
            count=1,
        )
        changes.append("hero: src direct + dimensions + fetchpriority")

    if PRELOAD not in changed:
        anchor = '<link rel="canonical" href="https://ungelec.fr/">'
        assert changed.count(anchor) == 1, "Canonical introuvable"
        changed = changed.replace(anchor, anchor + "\r\n" + PRELOAD, 1)
        changes.append("hero prechargee")

    INDEX.write_bytes(changed.encode("utf-8"))

    report = {
        "changes": changes or ["aucun changement"],
        "before_bytes": len(original),
        "after_bytes": INDEX.stat().st_size,
        "reduction_percent": round(100 * (1 - INDEX.stat().st_size / len(original)), 2),
        "assets": assets,
        "byte_exact_reconstruction": bool(assets),
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
