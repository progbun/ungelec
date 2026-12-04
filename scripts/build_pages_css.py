#!/usr/bin/env python3
"""Génère pages.css : feuille de style des pages secondaires, extraite de la v50.

La page d'accueil v50 embarque sa feuille de style dans index.html. Les pages
secondaires (villes, tarifs, conseils, mentions) utilisent ce fichier commun,
augmenté d'une couche de compatibilité pour les composants historiques.

Usage : python scripts/build_pages_css.py
"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
EXTRA = ROOT / "scripts" / "pages-extra.css"


def main() -> None:
    index = (ROOT / "index.html").read_text(encoding="utf-8")
    blocks = re.findall(r"<style[^>]*>(.*?)</style>", index, re.S)
    # Le premier bloc est la charte du site, le second le CSS de Leaflet.
    css = blocks[0].strip()
    extra = EXTRA.read_text(encoding="utf-8").strip()
    out = (
        "/* Charte UNGÉLEC v50 — extraite de index.html par scripts/build_pages_css.py */\n"
        + css
        + "\n\n"
        + extra
        + "\n"
    )
    (ROOT / "pages.css").write_text(out, encoding="utf-8")
    print(f"pages.css écrit : {len(out)} caractères")


if __name__ == "__main__":
    main()
