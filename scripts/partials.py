"""Fragments HTML partagés par les pages secondaires (charte v50)."""

TEL = "+33681924029"
TEL_AFFICHE = "06 81 92 40 29"
MAIL = "contact@ungelec.fr"
WHATSAPP = "https://wa.me/33681924029?text=Bonjour%20UNG%C3%89LEC%2C%20je%20souhaite%20un%20devis."
FACEBOOK = "https://www.facebook.com/people/Ung%C3%A9lec/61596509217699/"

VILLES_LIEES = [
    ("electricien-montrevel.html", "Montrevel-en-Bresse"),
    ("electricien-jayat.html", "Jayat"),
    ("electricien-marsonnas.html", "Marsonnas"),
    ("electricien-attignat.html", "Attignat"),
    ("electricien-polliat.html", "Polliat"),
    ("electricien-viriat.html", "Viriat"),
    ("electricien-bourg-en-bresse.html", "Bourg-en-Bresse"),
    ("electricien-saint-denis-les-bourg.html", "Saint-Denis-lès-Bourg"),
    ("electricien-ceyzeriat.html", "Ceyzériat"),
    ("electricien-macon.html", "Mâcon"),
]

import sys
from pathlib import Path as _Path

sys.path.insert(0, str(_Path(__file__).resolve().parent))
# Header et footer communs a toutes les pages : source unique scripts/gen_layout.py (issue #94).
from gen_layout import FOOTER_SECONDAIRE as FOOTER, HEADER_SECONDAIRE as HEADER  # noqa: E402

VILLES_FOOTER = "".join(
    f'<li><a href="{fichier}">{nom}</a></li>' for fichier, nom in VILLES_LIEES
)



MOBILE = f"""<div class="mobile-actions" id="mobile-actions"><div class="wrap">
<a class="btn outline" href="tel:{TEL}">Appeler</a>
<a class="btn dark" href="index.html#contact">Demander un devis</a>
</div></div>"""

SCRIPT = """<script src="pages.js" defer></script>"""

ICONS = """<link rel="icon" href="logo.svg" type="image/svg+xml">
<link rel="icon" href="favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="manifest" href="manifest.webmanifest">"""


def shell(*, title, description, canonical, main, jsonld, og_type="website", robots="index, follow"):
    """Assemble une page secondaire complète."""
    return f"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<meta name="robots" content="{robots}">
<meta name="author" content="UNGÉLEC — Bunly UNG E.I.">
<meta name="geo.region" content="FR-01">
<meta name="geo.placename" content="Malafretaz">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="UNGÉLEC">
<meta property="og:locale" content="fr_FR">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="https://ungelec.fr/og-cover.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="https://ungelec.fr/og-cover.png">
<meta name="theme-color" content="#132238">
{ICONS}
<link rel="stylesheet" href="pages.css">
<link rel="stylesheet" href="navigation.css">
<script type="application/ld+json">
{jsonld}
</script>
</head>
<body>
<a class="skip" href="#principal">Aller au contenu</a>
{HEADER}
<main id="principal" tabindex="-1">
{main}
</main>
{MOBILE}
{FOOTER}
{SCRIPT}
</body>
</html>
"""
