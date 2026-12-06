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
    ("electricien-amberieu.html", "Ambérieu-en-Bugey"),
    ("electricien-oyonnax.html", "Oyonnax"),
    ("electricien-villefranche.html", "Villefranche-sur-Saône"),
    ("electricien-lons-le-saunier.html", "Lons-le-Saunier"),
]

HEADER = """<header class="bar"><div class="wrap">
<a class="brand" href="index.html" aria-label="UNGÉLEC, accueil"><img class="brand-mark" src="logo.svg" width="36" height="40" alt="">UNGÉLEC</a>
<button type="button" class="btn outline nav-toggle" id="nav-toggle" aria-expanded="false" aria-controls="main-nav">Menu</button>
<nav class="nav" id="main-nav" aria-label="Navigation principale">
<a href="index.html#accueil">Accueil</a><a href="index.html#services">Services</a><a href="tarifs.html">Tarifs</a><a href="index.html#zone">Zone d’intervention</a><a href="index.html#realisations">Réalisations</a><a href="index.html#faq">FAQ</a>
</nav><a class="btn dark header-quote" href="index.html#contact">Demander un devis</a>
</div></header>"""

VILLES_FOOTER = "".join(
    f'<li><a href="{fichier}">{nom}</a></li>' for fichier, nom in VILLES_LIEES
)

FOOTER = f"""<footer class="footer"><div class="wrap">
<div><strong>UNGÉLEC</strong><p>Bunly Ung · Malafretaz (01340)</p><p>SIREN 824 533 103 · SIRET 824 533 103 00027</p></div>
<div><strong>Contact</strong><p><a href="tel:{TEL}">{TEL_AFFICHE}</a><br><a href="mailto:{MAIL}">{MAIL}</a></p><p>Lun, mar, jeu, ven 8 h–19 h<br>Mer, sam 8 h–12 h</p><a class="btn whatsapp" href="{WHATSAPP}">WhatsApp</a> <a class="btn whatsapp" href="{FACEBOOK}" rel="noopener">Page Facebook</a></div>
<div><strong>Informations</strong><p><a href="tarifs.html">Tarifs</a><br><a href="conseils.html">Conseils</a><br><a href="index.html#services">Prestations</a><br><a href="mentions-legales.html">Mentions légales</a><br><a href="politique-confidentialite.html">Confidentialité</a></p></div>
</div>
<div class="wrap footer-zone"><strong>Zone d’intervention</strong><ul class="tags">{VILLES_FOOTER}</ul></div></footer>"""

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
