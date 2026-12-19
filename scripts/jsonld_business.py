"""Source unique des donnees structurees JSON-LD d'UNGELEC (site-new#41, S02/S07).

Un seul bloc `#business` (`https://ungelec.fr/#business`), identique sur toutes
les pages publiques qui portent l'entite. Les generateurs (gen_layout,
gen_villes, gen_tarifs) et partials.py lisent ces constantes ; aucune page
generee n'est retouchee a la main.

Choix documentes :
- `telephone` : format international reel de l'entreprise (celui des liens
  `tel:` et de WhatsApp), jamais une valeur masquee par des asterisques comme
  l'ancien bloc de pro-partenariats.
- `address.streetAddress` : « 370 route du Costal » est deja publie en clair
  sur toutes les pages (pied de page) et dans mentions-legales.html : la rue
  peut donc figurer dans le JSON-LD, sans publier de donnee nouvelle.
- `geo` : point BAN de l'adresse exacte (api-adresse.data.gouv.fr,
  type=housenumber, score 0.9519, 46.328245 / 5.143179), coherent avec le
  siege INSEE (46.328221 / 5.143331) et le noeud OSM 1390019788
  (46.3281785 / 5.1431207). L'ancien point (46.3247 / 5.1475) etait le centre
  de Malafretaz, a ~0,51 km.
- `areaServed` : Malafretaz (siege) + les 10 communes qui ont une page
  dediee sur le site ; aucune commune supplementaire n'est inventee.
- `aggregateRating` : volontairement absent (aucune note/avis verifiable
  publiee sur le site).
"""
from __future__ import annotations

import copy
import json
import re

BASE = "https://ungelec.fr/"
BUSINESS_ID = f"{BASE}#business"
WEBSITE_ID = f"{BASE}#website"

TEL = "+33681924029"
TEL_AFFICHE = "06 81 92 40 29"
MAIL = "contact@ungelec.fr"
GOOGLE_PROFILE = "https://g.page/r/CTxR1ZUKkInJEBQ"
FACEBOOK = "https://www.facebook.com/people/Ung%C3%A9lec/61596509217699/"
WHATSAPP = "https://wa.me/33681924029?text=Bonjour%20UNG%C3%89LEC%2C%20je%20souhaite%20un%20devis."

ADDRESS = {
    "@type": "PostalAddress",
    "streetAddress": "370 route du Costal",
    "addressLocality": "Malafretaz",
    "postalCode": "01340",
    "addressRegion": "Ain",
    "addressCountry": "FR",
}

# Point BAN de l'adresse (voir en-tete) ; source verifiable : api-adresse.data.gouv.fr.
GEO = {"@type": "GeoCoordinates", "latitude": 46.328245, "longitude": 5.143179}

OPENING_HOURS = [
    {
        "@type": "OpeningHoursSpecification",
        "dayOfWeek": ["Monday", "Tuesday", "Thursday", "Friday"],
        "opens": "08:00",
        "closes": "19:00",
    },
    {
        "@type": "OpeningHoursSpecification",
        "dayOfWeek": ["Wednesday", "Saturday"],
        "opens": "08:00",
        "closes": "12:00",
    },
]

VILLES_DESSERVIES = [
    "Malafretaz",
    "Montrevel-en-Bresse",
    "Jayat",
    "Marsonnas",
    "Attignat",
    "Polliat",
    "Viriat",
    "Bourg-en-Bresse",
    "Saint-Denis-lès-Bourg",
    "Ceyzériat",
    "Mâcon",
]
AREA_SERVED = [{"@type": "City", "name": nom} for nom in VILLES_DESSERVIES]

SAME_AS = [GOOGLE_PROFILE, FACEBOOK]
IDENTIFIER = {"@type": "PropertyValue", "name": "SIREN", "value": "824533103"}
IMAGE = f"{BASE}og-cover.png"
LOGO = f"{BASE}logo.svg"
PRICE_RANGE = "€€"


def business() -> dict:
    """Bloc `#business` canonique (copie neuve a chaque appel)."""
    return {
        "@type": ["Electrician", "HomeAndConstructionBusiness", "LocalBusiness"],
        "@id": BUSINESS_ID,
        "name": "UNGÉLEC",
        "legalName": "Bunly UNG E.I.",
        "url": BASE,
        "telephone": TEL,
        "email": MAIL,
        "image": IMAGE,
        "logo": LOGO,
        "address": copy.deepcopy(ADDRESS),
        "geo": copy.deepcopy(GEO),
        "openingHoursSpecification": copy.deepcopy(OPENING_HOURS),
        "priceRange": PRICE_RANGE,
        "areaServed": copy.deepcopy(AREA_SERVED),
        "sameAs": list(SAME_AS),
        "identifier": copy.deepcopy(IDENTIFIER),
    }


def carte_jsonld() -> dict:
    """JSON-LD de la page autonome /carte/ : entite + page, rien de plus."""
    return {
        "@context": "https://schema.org",
        "@graph": [
            business(),
            {
                "@type": "WebPage",
                "@id": f"{BASE}carte/",
                "url": f"{BASE}carte/",
                "name": "UNGELEC — Carte de visite",
                "inLanguage": "fr-FR",
                "about": {"@id": BUSINESS_ID},
                "publisher": {"@id": BUSINESS_ID},
                "isPartOf": {"@id": WEBSITE_ID},
            },
        ],
    }


def _detecter_indent(corps: str) -> int:
    for ligne in corps.split("\n"):
        if ligne.strip():
            espaces = len(ligne) - len(ligne.lstrip(" "))
            if espaces:
                return espaces
    return 2


def _fusionner(node: dict) -> tuple[dict, bool]:
    """Remplace les champs canoniques, conserve les extensions de la page."""
    attendu = business()
    for cle, valeur in node.items():
        if cle not in attendu:
            attendu[cle] = valeur
    return attendu, attendu != node


BLOC_RE = re.compile(r'(<script type="application/ld\+json">)(.*?)(</script>)', re.S)


def harmoniser_html(html: str) -> tuple[str, bool]:
    """Aligne le bloc #business de chaque JSON-LD present dans la page."""
    modifie = False

    def remplacer(m: re.Match) -> str:
        nonlocal modifie
        ouverture, corps, fermeture = m.group(1), m.group(2), m.group(3)
        try:
            donnees = json.loads(corps)
        except ValueError:
            return m.group(0)
        if isinstance(donnees, dict) and isinstance(donnees.get("@graph"), list):
            noeuds = donnees["@graph"]
            racine = None
        elif isinstance(donnees, dict):
            noeuds = [donnees]
            racine = donnees
        else:
            return m.group(0)
        touche = False
        for i, noeud in enumerate(noeuds):
            if isinstance(noeud, dict) and noeud.get("@id") == BUSINESS_ID:
                nouveau, change = _fusionner(noeud)
                if change:
                    noeuds[i] = nouveau
                    touche = True
        if not touche:
            return m.group(0)
        modifie = True
        charge = racine if racine is not None else donnees
        indent = _detecter_indent(corps)
        tete = "\n" if corps.startswith("\n") else ""
        queue = "\n" if corps.endswith("\n") else ""
        return (
            f"{ouverture}{tete}"
            f"{json.dumps(charge, ensure_ascii=False, indent=indent)}"
            f"{queue}{fermeture}"
        )

    return BLOC_RE.sub(remplacer, html), modifie


def carte_avec_jsonld(html: str) -> tuple[str, bool]:
    """Insere (une seule fois) le JSON-LD minimal de /carte/ avant </head>."""
    if BLOC_RE.search(html):
        return html, False
    if "</head>" not in html:
        return html, False
    charge = json.dumps(carte_jsonld(), ensure_ascii=False, indent=2)
    bloc = (
        '<script type="application/ld+json">\n'
        f"{charge}\n"
        "</script>\n"
    )
    return html.replace("</head>", f"{bloc}</head>", 1), True
