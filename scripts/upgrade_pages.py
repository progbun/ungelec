#!/usr/bin/env python3
"""Aligne les pages secondaires restantes sur la charte et les faits de la v50.

Les pages conservent leur contenu propre ; seuls l'en-tête, le pied de page,
les feuilles de style et quelques formulations obsolètes sont remplacés.

Usage : python scripts/upgrade_pages.py
"""
from html import unescape
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from partials import shell

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://ungelec.fr/"

PAGES = [
    "conseils.html",
    "conseil-prix-tableau-electrique.html",
    "conseil-mise-aux-normes.html",
    "conseil-habilitation-electrique.html",
    "mentions-legales.html",
    "politique-confidentialite.html",
    "404.html",
    "merci.html",
]

NOINDEX = {"404.html", "merci.html"}

# Remplacements de faits obsolètes (v50).
FIXES = [
    ("Devis valable 30 jours, acompte 30 %,", "Devis gratuit, valable 30 jours,"),
    ("devis valable 30 jours, acompte 30 %,", "devis gratuit, valable 30 jours,"),
    ("Oui, 30 % avant le démarrage du chantier ; le solde est réglé à la fin des travaux.",
     "L’établissement du devis est gratuit ; il détaille la main-d’œuvre, les fournitures et le déplacement éventuel."),
    ("Faut-il un acompte&nbsp;?", "Le devis est-il payant&nbsp;?"),
    ("vidéosurveillance", "caméras et interphonie"),
    ("Vidéosurveillance", "Caméras et interphonie"),
    ("Gratuit jusqu'à 10 km, puis 30 € (10–20 km), 45 € (20–30 km) ou 60 € (30–50 km). Au-delà de 50 km : sur devis.",
     "Offert jusqu’à 30 km par la route, puis 25 € de 30 à 40 km, 45 € de 40 à 50 km, et sur devis au-delà de 50 km."),
    ("Déplacement offert jusqu'à 10 km, puis 30 € (10–20 km), 45 € (20–30 km) et 60 € (30–50 km). Au-delà de 50 km : sur devis.",
     "Déplacement offert jusqu’à 30 km par la route, puis 25 € de 30 à 40 km, 45 € de 40 à 50 km, et sur devis au-delà de 50 km."),
]

# Liens internes corrigés (la v50 est une page unique routée par hash).
LINKS = [
    ('href="index.html#devis"', 'href="index.html#contact"'),
    ('href="index.html#electricite"', 'href="index.html#services/electricite"'),
    ('href="#devis"', 'href="#contact"'),
    ('href="#contenu"', 'href="#principal"'),
]


def extract(pattern: str, text: str, default: str = "") -> str:
    match = re.search(pattern, text, re.S)
    return match.group(1).strip() if match else default


def upgrade(name: str) -> None:
    path = ROOT / name
    source = path.read_text(encoding="utf-8")

    title = unescape(extract(r"<title>(.*?)</title>", source))
    description = unescape(extract(r'name="description" content="(.*?)"', source))
    canonical = extract(r'rel="canonical" href="(.*?)"', source) or f"{BASE}{name}"
    jsonld = extract(r'<script type="application/ld\+json">(.*?)</script>', source) or "{}"

    main = extract(r"<main[^>]*>(.*?)</main>", source)
    if not main:
        raise SystemExit(f"{name} : bloc <main> introuvable")

    for old, new in FIXES + LINKS:
        main = main.replace(old, new)

    main = main.replace(" : ", "\u00a0: ")

    html = shell(
        title=title,
        description=description,
        canonical=canonical,
        main=main.strip(),
        jsonld=jsonld.strip(),
        robots="noindex, follow" if name in NOINDEX else "index, follow",
    )
    path.write_text(html, encoding="utf-8", newline="\r\n")
    print(f"{name} : {len(html)} caractères")


def main() -> None:
    for name in PAGES:
        upgrade(name)


if __name__ == "__main__":
    main()
