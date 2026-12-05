#!/usr/bin/env python3
"""Redimensionne l'aperçu cartographique de la section « zone ».

L'image d'origine (1680x1932) est affichée au maximum à 565x650 px CSS
(#travel-map-preview : width 100 %, max-height 650 px, object-fit contain).
La conserver en 1680 px de large coûtait 537 Ko pour un rendu identique.

Le script produit img/carte-regionale.webp en 1140 px de large (2x la taille
d'affichage), met à jour le src et les dimensions dans index.html, puis
supprime l'ancien fichier inline. Idempotent.

Usage : python scripts/optimize_map_preview.py
"""
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "index.html"
TARGET = ROOT / "img" / "carte-regionale.webp"
WIDTH = 1140
QUALITY = 82

PATTERN = '<img id="travel-map-preview"'


def main() -> None:
    text = INDEX.read_bytes().decode("utf-8")
    start = text.index(PATTERN)
    end = text.index(">", start) + 1
    tag = text[start:end]

    if 'src="img/carte-regionale.webp"' in tag:
        print("déjà optimisé")
        return

    src = tag.split('src="', 1)[1].split('"', 1)[0]
    source = ROOT / src
    assert source.exists(), f"source absente : {source}"
    before_bytes = source.stat().st_size

    with Image.open(source) as image:
        height = round(image.height * WIDTH / image.width)
        resized = image.convert("RGB").resize((WIDTH, height), Image.LANCZOS)
        resized.save(TARGET, "WEBP", quality=QUALITY, method=6)

    new_tag = tag.replace(f'src="{src}"', 'src="img/carte-regionale.webp"')
    new_tag = new_tag.replace('width="1680"', f'width="{WIDTH}"')
    new_tag = new_tag.replace('height="1932"', f'height="{height}"')
    INDEX.write_bytes(text.replace(tag, new_tag, 1).encode("utf-8"))

    if src.startswith("img/inline-"):
        source.unlink()

    print(
        f"{src} ({before_bytes} o) -> "
        f"img/carte-regionale.webp ({TARGET.stat().st_size} o, {WIDTH}x{height})"
    )


if __name__ == "__main__":
    main()
