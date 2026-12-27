#!/usr/bin/env python3
"""Génère le bloc de redirections 301 « sans extension -> .html » du .htaccess.

Pourquoi : sur OVH mutualisé, MultiViews résout /tarifs vers tarifs.html avant
mod_rewrite (Content-Location: tarifs.html, TCN: choice), et le test
`%{DOCUMENT_ROOT}%{REQUEST_URI}.html -f` ne se déclenche pas. Les deux URLs
répondent 200 : signal SEO dilué. Un RedirectMatch explicite, évalué en phase de
traduction d'URL et avant MultiViews, n'a aucune de ces dépendances.

Source de vérité : les fichiers du dépôt. Le bloc est régénéré :

    python scripts/gen_redirects.py          # réécrit .htaccess
    python scripts/gen_redirects.py --check  # code 1 si le bloc est périmé (CI)

Ajouter une page .html puis lancer le script suffit à la couvrir.
"""
from __future__ import annotations

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
HTACCESS = ROOT / ".htaccess"
START = "# BEGIN redirects-extensionless (genere par scripts/gen_redirects.py)"
END = "# END redirects-extensionless"

# Redirections deja gerees par une regle dediee du .htaccess : ne pas inclure
# dans l'alternation, sinon /nfc ferait /nfc -> /nfc.html -> /carte/ (2 sauts).
SKIP_STEMS = {"index", "404", "google774b4583880205f7", "nfc"}
SITE = "https://ungelec.fr"
RESOURCES = {"sitemap": "sitemap.xml", "robots": "robots.txt", "ai": "ai.txt", "llms": "llms.txt"}
SPECIAL = {"nfc": "/carte/"}
# Sous-chemins /nfc/... demandes par l'issue #25 : 301 vers des destinations reelles.
NFC_SUBPATHS = [
    ("nfc/contact", f"{SITE}/carte/contact.vcf"),
    ("nfc/avis", "https://g.page/r/CTxR1ZUKkInJEBQ"),
    ("nfc/devis", f"{SITE}/?prestation=electricite#contact"),
    ("nfc/services", f"{SITE}/services.html"),
    ("nfc/flyer", f"{SITE}/carte/"),
]


def page_slugs() -> list[str]:
    return [f.stem for f in sorted(ROOT.glob("*.html")) if f.stem not in SKIP_STEMS and not f.stem.endswith("-preview")]


def build_block() -> str:
    slugs = page_slugs()
    lines = [
        START,
        "# Ne pas editer a la main : relancer scripts/gen_redirects.py.",
        "# mod_rewrite (phase de traduction d'URL) : ces regles s'appliquent reellement",
        "# sur OVH mutualise, contrairement a mod_alias qui y est ignore.",
        "# MultiViews resout /tarifs vers tarifs.html avant toute redirection : on le",
        "# coupe ici pour que ces 301 soient les seules reponses possibles.",
        "Options -MultiViews",
        "<IfModule mod_rewrite.c>",
        "  RewriteEngine On",
    ]
    if slugs:
        alt = "|".join(re.escape(s) for s in slugs)
        lines.append(f"  RewriteRule ^({alt})/?$ {SITE}/$1.html [R=301,L]")
    for slug, target in sorted(SPECIAL.items()):
        lines.append(f"  RewriteRule ^{slug}/?$ {SITE}{target} [R=301,L]")
    for slug, target in sorted(RESOURCES.items()):
        lines.append(f"  RewriteRule ^{slug}/?$ {SITE}/{target} [R=301,L]")
    # Sous-chemins NFC stables (issue site-new #25) : destinations fonctionnelles
    for path, target in NFC_SUBPATHS:
        flags = "R=301,L,NE" if "#" in target else "R=301,L"
        lines.append(f"  RewriteRule ^{path}/?$ {target} [{flags}]")
    lines.append("</IfModule>")
    lines.append(END)
    return "\n".join(lines)


def main() -> int:
    check = "--check" in sys.argv
    text = HTACCESS.read_text(encoding="utf-8")
    block = build_block()
    m = re.search(re.escape(START) + r".*?" + re.escape(END), text, re.S)
    old = m.group(0) if m else None
    if old == block:
        print("bloc a jour")
        return 0
    if check:
        print("bloc perime : relancer scripts/gen_redirects.py", file=sys.stderr)
        return 1
    if old:
        text = text.replace(old, block)
    else:
        # Remplace l'ancienne regle MultiViews inoperante si encore presente.
        text = re.sub(
            r"  # Doublons sans extension.*?RewriteRule \^\(\[\^\.\]\+\)\$ /\$1\.html \[R=301,L\]\n",
            "",
            text,
            flags=re.S,
        )
        text = text.replace("\n</IfModule>", "\n</IfModule>\n\n" + block + "\n", 1)
    HTACCESS.write_text(text, encoding="utf-8", newline="\n")
    print(f"bloc ecrit : {len(page_slugs())} pages + {len(RESOURCES)} ressources")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
