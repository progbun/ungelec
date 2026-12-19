#!/usr/bin/env python3
"""Génère les pages « électricien à <ville> » dans la charte de la v50.

Usage : python scripts/gen_villes.py
"""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from partials import MAIL, TEL, TEL_AFFICHE, WHATSAPP, shell
from villes_data import VILLES, palier

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://ungelec.fr/"

DEVIS_URL = "index.html#contact"
TARIFS_URL = "index.html#tarifs"
ZONE_URL = "index.html#zone/bareme-deplacement"
SERVICES_URL = "index.html#services"


def fmt_km(distance: float) -> str:
    return f"{distance:.1f}".replace(".0", "").replace(".", ",")


def phrase_deplacement(ville: str, distance: float, route: str) -> str:
    p = palier(distance)
    if p == "offert":
        return f"Le déplacement est offert : {ville} se situe à {fmt_km(distance)} km par la route depuis Malafretaz, sous la limite de 30 km."
    if p == "25":
        return f"Le déplacement est de 25 € : {ville} se situe à {fmt_km(distance)} km par la route, entre 30 et 40 km."
    if p == "45":
        return f"Le déplacement est de 45 € : {ville} se situe à {fmt_km(distance)} km par la route, entre 40 et 50 km."
    return f"Le déplacement est sur devis : {ville} se situe à {fmt_km(distance)} km par la route, au-delà de 50 km."


SERVICES = [
    (
        "Électricité",
        "Éclairage, spots et appliques, remplacement de prises ou d’interrupteurs, recherche de panne et mise en sécurité. Tableau et rénovation sur devis, après examen du chantier.",
        "Décrire mes travaux",
    ),
    (
        "Borne de recharge (IRVE)",
        "Installation et mise en service d’une borne jusqu’à 3,7 kW sur une installation existante : contrôle de la puissance disponible, circuit dédié protégé, essai de charge.",
        "Demander un devis borne",
    ),
    (
        "Domotique, caméras et interphonie",
        "Équipements connectés, caméras intérieures ou extérieures, interphones et visiophones, détecteurs de présence et capteurs d’ouverture, réglés sur votre application.",
        "Demander un devis",
    ),
    (
        "Fourreau télécom bloqué",
        "Quand le technicien fibre n’a pas pu passer le câble : repérage du point de blocage à 169 € jusqu’à 1 h 30, ou repérage et débouchage simple à 249 € au total jusqu’à 2 h.",
        "Décrire mon fourreau",
    ),
    (
        "Petit bricolage",
        "Montage de petits meubles en kit, pose de cadres, tringles ou petites étagères sur support adapté, réglage d’équipements TV et branchement sur prises existantes.",
        "Regrouper mes petits travaux",
    ),
    (
        "Aide informatique",
        "Prise en main d’un ordinateur, d’une tablette ou d’un smartphone, configuration d’une imprimante, d’une box ou du Wi-Fi, aide aux sauvegardes.",
        "Décrire mon besoin",
    ),
]

TARIFS = [
    ("Électricité, taux horaire", "70 € / h"),
    ("Petit bricolage, taux horaire", "50 € / h"),
    ("Remplacement standard d’une prise ou d’un interrupteur", "Dès 95 €"),
    ("Recherche de panne électrique", "135 € jusqu’à 2 h"),
    ("Fourreau télécom privatif", "169 € ou 249 €"),
    ("Tableau, IRVE, domotique, caméras, informatique", "Sur devis"),
]


def render_ville(ville: dict) -> str:
    nom = ville["ville"]
    cp = ville["cp"]
    distance = ville["distance"]
    p = palier(distance)

    badge_deplacement = "Déplacement offert" if p == "offert" else "Déplacement sur devis"

    badges = "".join(
        f"<li>{texte}</li>"
        for texte in (
            badge_deplacement,
            "Devis gratuit",
            "Artisan local",
            "IRVE jusqu’à 3,7 kW",
        )
    )

    cartes = "\n".join(
        f'<article class="card"><span class="rule"></span><h3>{titre}</h3><p>{texte}</p>'
        f'<a href="{DEVIS_URL}">{lien}</a></article>'
        for titre, texte, lien in SERVICES
    )

    lignes_tarifs = "\n".join(
        f"<tr><td>{prestation}</td><td>{prix}</td></tr>" for prestation, prix in TARIFS
    )

    local_titre = ville["titre_local"]
    local_html = "".join(f"<p>{para}</p>" for para in ville["local"])

    exemples_html = ""
    if ville.get("exemples"):
        cartes_exemples = "\n".join(
            f'<article class="card"><h3>{titre}</h3><p>{texte}</p></article>'
            for titre, texte in ville["exemples"]
        )
        exemples_html = f"""<section class="section tint">
<div class="wrap">
<div class="section-title"><h2>Trois chantiers types à {nom}</h2><a href="{SERVICES_URL}">Voir toutes les prestations</a></div>
<div class="grid">
{cartes_exemples}
</div>
</div>
</section>"""

    faq = [
        (
            f"Intervenez-vous à {nom} ?",
            f"Oui. {nom} ({cp}) se situe à {fmt_km(distance)} km de mon atelier de Malafretaz, "
            f"{ville['route']}. {phrase_deplacement(nom, distance, ville['route'])}",
        ),
        (
            f"Quels travaux faites-vous à {nom} ?",
            "Électricité (éclairage, prises et interrupteurs, recherche de panne, tableau et mise en sécurité sur devis), "
            "borne de recharge IRVE jusqu’à 3,7 kW, domotique, caméras et interphonie, débouchage de fourreau télécom, "
            "petit bricolage et aide informatique.",
        ),
        (
            f"Comment obtenir un devis à {nom} ?",
            f"Le devis est gratuit. Décrivez vos travaux via le formulaire du site, par téléphone au {TEL_AFFICHE} "
            "ou par WhatsApp, avec quelques photos si elles aident à comprendre la situation.",
        ),
        (
            "Le déplacement est-il en supplément ?",
            f"{phrase_deplacement(nom, distance, ville['route'])} Le barème complet est consultable sur la page "
            "zone d’intervention.",
        ),
    ] + ville.get("faq_extra", [])

    faq_html = "\n".join(
        f"<details><summary>{question}</summary><p>{reponse}</p></details>"
        for question, reponse in faq
    )

    zone_paras = (
        f"<p>{phrase_deplacement(nom, distance, ville['route'])}</p>"
        f"<p>Autour de {nom}, je passe aussi par {ville['voisines']}, souvent dans le même déplacement.</p>"
        '<p>Le barème est simple : offert jusqu’à 30 km par la route, 25 € de 30 à 40 km, '
        "45 € de 40 à 50 km, puis sur devis. Bourg-en-Bresse se situe à environ 16 km ; pour Mâcon, la gratuité dépend de l’adresse réelle.</p>"
    )

    jsonld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Accueil", "item": BASE},
                    {
                        "@type": "ListItem",
                        "position": 2,
                        "name": f"Électricien à {nom}",
                        "item": f"{BASE}{ville['fichier']}",
                    },
                ],
            },
            {
                "@type": ["Electrician", "HomeAndConstructionBusiness", "LocalBusiness"],
                "@id": f"{BASE}#business",
                "name": "UNGÉLEC",
                "url": BASE,
                "telephone": TEL,
                "email": MAIL,
                "image": f"{BASE}og-cover.png",
                "address": {
                    "@type": "PostalAddress",
                    "streetAddress": "370 route du Costal",
                    "addressLocality": "Malafretaz",
                    "postalCode": "01340",
                    "addressRegion": "Ain",
                    "addressCountry": "FR",
                },
                "geo": {"@type": "GeoCoordinates", "latitude": 46.3247, "longitude": 5.1475},
                "areaServed": [
                    {"@type": "City", "name": "Malafretaz"},
                    {"@type": "City", "name": nom},
                ],
            },
            {
                "@type": "Service",
                "serviceType": "Électricité et multi-services",
                "areaServed": {"@type": "City", "name": nom},
                "provider": {"@id": f"{BASE}#business"},
            },
            {
                "@type": "FAQPage",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": question,
                        "acceptedAnswer": {"@type": "Answer", "text": reponse},
                    }
                    for question, reponse in faq
                ],
            },
        ],
    }

    main = f"""<div class="wrap"><nav class="crumbs" aria-label="Fil d’Ariane"><a href="index.html">Accueil</a> <span aria-hidden="true">›</span> <span aria-current="page">Électricien à {nom}</span></nav></div>
<section class="section">
<div class="wrap stack">
<header class="section__head">
<p class="eyebrow">Artisan électricien · {cp}</p>
<h1>Électricien &amp; multi-services à {nom} ({cp})</h1>
<p class="lead">{ville['intro']}</p>
</header>
<div class="actions">
<a class="btn" href="{DEVIS_URL}">Demander un devis</a>
<a class="btn outline" href="tel:{TEL}">{TEL_AFFICHE}</a>
<a class="btn whatsapp" href="{WHATSAPP}" target="_blank" rel="noopener">WhatsApp</a>
</div>
<ul class="tags">{badges}</ul>
</div>
</section>

<section class="section tint">
<div class="wrap">
<div class="section-title"><h2>Ce que je fais à {nom}</h2><a href="{SERVICES_URL}">Toutes les prestations</a></div>
<div class="grid">
{cartes}
</div>
</div>
</section>

<section class="section">
<div class="wrap split">
<div class="stack">
<h2>{local_titre}</h2>
{local_html}
</div>
<aside class="callout">
<h2>{badge_deplacement}</h2>
<p>{phrase_deplacement(nom, distance, ville['route'])}</p>
<p>Le devis est gratuit et détaille la main-d’œuvre, les fournitures et le déplacement éventuel avant tout accord.</p>
<div class="actions"><a class="btn" href="{DEVIS_URL}">Demander un prix</a><a class="btn outline" href="{ZONE_URL}">Voir le barème</a></div>
</aside>
</div>
</section>

{exemples_html}
<section class="section">
<div class="wrap">
<div class="section-title"><h2>Tarifs repères</h2><a href="tarifs.html">Voir tous les tarifs</a></div>
<div class="table-frame"><table>
<thead><tr><th scope="col">Prestation</th><th scope="col">Montant indicatif</th></tr></thead>
<tbody>
{lignes_tarifs}
</tbody>
</table></div>
<p class="note">Prix de main-d’œuvre, hors fournitures. Le déplacement est offert jusqu’à 30 km par la route, puis 25 € de 30 à 40 km, 45 € de 40 à 50 km, et sur devis au-delà. Le tarif dès 95 € concerne le remplacement standard d’un appareil sur un point existant.</p>
</div>
</section>

<section class="section tint">
<div class="wrap">
<div class="section-title"><h2>Questions fréquentes — {nom}</h2></div>
<div class="faq">
{faq_html}
</div>
</div>
</section>

<section class="section">
<div class="wrap">
<aside class="callout">
<h2>Un projet à {nom} ?</h2>
<p>Décrivez le résultat attendu, même si vous ignorez la cause du problème. Je réponds avec un devis gratuit et un créneau.</p>
<div class="actions"><a class="btn" href="{DEVIS_URL}">Demander un devis</a><a class="btn outline" href="tel:{TEL}">{TEL_AFFICHE}</a><a class="btn outline" href="{WHATSAPP}" target="_blank" rel="noopener">WhatsApp</a></div>
</aside>
</div>
</section>"""

    main = main.replace(" : ", "\u00a0: ")

    title = f"Électricien à {nom} ({cp}) — UNGÉLEC"
    description = (
        f"Électricien et multi-services à {nom} ({cp}) : dépannage, éclairage, prises, "
        f"IRVE 3,7 kW, domotique. {badge_deplacement}, devis gratuit."
    )

    return shell(
        title=title,
        description=description,
        canonical=f"{BASE}{ville['fichier']}",
        main=main,
        jsonld=json.dumps(jsonld, ensure_ascii=False, indent=1),
    )


def main() -> None:
    for ville in VILLES:
        html = render_ville(ville)
        (ROOT / ville["fichier"]).write_text(html, encoding="utf-8", newline="\r\n")
        print(f"{ville['fichier']} : {len(html)} caractères")


if __name__ == "__main__":
    main()
