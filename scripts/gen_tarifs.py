#!/usr/bin/env python3
"""Génère tarifs.html dans la charte v50, à partir des montants de index.html.

Usage : python scripts/gen_tarifs.py
"""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from partials import MAIL, TEL, TEL_AFFICHE, WHATSAPP, shell

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://ungelec.fr/"
DEVIS_URL = "index.html#contact"
ZONE_URL = "index.html#zone"

TARIFS = [
    ("Électricité, taux horaire", "70 € / h"),
    ("Petit bricolage, taux horaire", "50 € / h"),
    ("Montage de mobilier en kit", "dès 60 € par meuble"),
    ("Suspension de TV sur support fourni", "dès 90 €, jusqu’à 1 h 30"),
    ("Fixation de miroir ou de tableau", "dès 55 €"),
    ("Réfection de joint de silicone (douche, cuisine)", "dès 90 € par zone"),
    ("Remplacement de poignée ou de serrure en porte existante", "dès 95 € (hors fournitures)"),
    ("Réglage de porte coulissante", "dès 75 €"),
    ("Pose de moustiquaire", "dès 45 € par fenêtre (hors fournitures)"),
    ("Débouchage de siphon ou d’évier", "dès 89 €"),
    ("Installation d’électroménager (four, micro-ondes encastrable, hotte)", "dès 90 €"),
    ("Remplacement standard d’une prise ou d’un interrupteur sur point existant", "Dès 95 € (hors fournitures)"),
    ("Recherche de panne électrique", "135 € forfait jusqu’à 2 h"),
    ("Tableau, mise en sécurité, rénovation, informatique, domotique, caméras, interphones et capteurs", "Sur devis"),
    ("Prise renforcée 16 A pour véhicule électrique : circuit dédié, disjoncteur 20 A, fournie et posée, tracé de moins de 20 m, protection différentielle type A déjà libre au tableau", "500 à 600 €"),
    ("Prise renforcée 16 A avec création de la protection différentielle adaptée (interrupteur différentiel type A)", "720 à 900 €"),
    ("Borne de recharge murale jusqu’à 3,7 kW (monophasé), fournie et posée avec ses protections, tracé de moins de 20 m", "1 350 à 1 700 €"),
    ("Pose seule d’une borne fournie par le client, jusqu’à 3,7 kW, avec protections, tracé de moins de 20 m", "700 à 850 €"),
    ("Fourreau télécom privatif : repérage du blocage", "169 € jusqu’à 1 h 30"),
    ("Fourreau télécom privatif : repérage et débouchage simple", "249 € au total jusqu’à 2 h"),
]

DEPLACEMENTS = [
    ("Jusqu’à 30 km par la route", "Offert"),
    ("Plus de 30 km et jusqu’à 40 km", "25 €"),
    ("Plus de 40 km et jusqu’à 50 km", "45 €"),
    ("Au-delà de 50 km", "Sur devis"),
]

FAQ = [
    (
        "Les prix affichés sont-ils définitifs ?",
        "Ce sont des montants indicatifs de main-d’œuvre. Le devis écrit, établi après description du besoin et examen du chantier, fixe le prix applicable avant tout accord.",
    ),
    (
        "Le matériel est-il compris ?",
        "Non, sauf mention contraire. Les fournitures éventuelles sont chiffrées à part. Si vous avez déjà du matériel, indiquez les références pour vérifier sa compatibilité.",
    ),
    (
        "Comment est facturé le déplacement ?",
        "Il est offert jusqu’à 30 km par la route en aller simple depuis Malafretaz, y compris pour Bourg-en-Bresse et Mâcon. De 30 à 40 km, il est de 25 € ; de 40 à 50 km, de 45 € ; au-delà de 50 km, il est chiffré sur devis. Le montant figure sur le devis.",
    ),
    (
        "Comment est facturé le temps passé ?",
        "Pour les interventions au taux horaire, le temps passé sur place est facturé au prorata, sans arrondi à l’heure supérieure. Le forfait de recherche de panne est de 135 € jusqu’à 2 h ; au-delà, le temps supplémentaire est facturé à 70 € par heure, après votre accord.",
    ),
    (
        "Le devis est-il payant ?",
        "Non, l’établissement du devis est gratuit. Il détaille la main-d’œuvre, les fournitures et le déplacement éventuel.",
    ),
]


def main() -> None:
    lignes = "\n".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in TARIFS)
    lignes_dep = "\n".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in DEPLACEMENTS)
    faq_html = "\n".join(
        f"<details><summary>{q}</summary><p>{r}</p></details>" for q, r in FAQ
    )

    jsonld = {
        "@context": "https://schema.org",
        "@graph": [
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
                "areaServed": [{"@type": "City", "name": "Malafretaz"}, {"@type": "City", "name": "Bourg-en-Bresse"}],
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Accueil", "item": BASE},
                    {"@type": "ListItem", "position": 2, "name": "Tarifs", "item": f"{BASE}tarifs.html"},
                ],
            },
            {
                "@type": "FAQPage",
                "mainEntity": [
                    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}}
                    for q, r in FAQ
                ],
            },
        ],
    }

    main_html = f"""<div class="wrap"><nav class="crumbs" aria-label="Fil d’Ariane"><a href="index.html">Accueil</a> <span aria-hidden="true">›</span> <span aria-current="page">Tarifs</span></nav></div>
<section class="section">
<div class="wrap split">
<div class="stack">
<h1>Tarifs et déplacements</h1>
<p class="lead">Des montants de main-d’œuvre annoncés avant l’intervention, hors fournitures précisées au devis. Le devis est gratuit et le déplacement est offert jusqu’à 30 km par la route, Bourg-en-Bresse et Mâcon inclus.</p>
<div class="actions">
<a class="btn" href="{DEVIS_URL}">Demander un devis</a>
<a class="btn outline" href="tel:{TEL}">{TEL_AFFICHE}</a>
<a class="btn whatsapp" href="{WHATSAPP}" target="_blank" rel="noopener">WhatsApp</a>
</div>
</div>
<aside class="callout">
<h2>Déplacement offert</h2>
<p>Jusqu’à 30 km par la route en aller simple depuis Malafretaz, y compris à Bourg-en-Bresse et à Mâcon.</p>
<p>Au-delà de 30 km, consultez le barème ci-dessous. Le montant est confirmé par écrit avant accord.</p>
<div class="actions"><a class="btn" href="{ZONE_URL}">Voir la zone</a></div>
</aside>
</div>
</section>

<section class="section tint">
<div class="wrap">
<div class="section-title"><h2>Prestations</h2><a href="index.html#services">Détail des prestations</a></div>
<div class="table-frame"><table>
<thead><tr><th scope="col">Prestation</th><th scope="col">Montant indicatif</th></tr></thead>
<tbody>
{lignes}
</tbody>
</table></div>
</div>
</section>

<section class="section">
<div class="wrap split">
<div class="stack">
<h2>Comment le prix est établi</h2>
<ul>
<li>L’établissement du devis est gratuit.</li>
<li>Les prix affichés concernent la main-d’œuvre ; les fournitures éventuelles sont chiffrées à part.</li>
<li>Le forfait de recherche de panne électrique est de 135 € jusqu’à 2 h. Au-delà, le temps supplémentaire est facturé à 70 € par heure, après votre accord.</li>
<li>Le tarif dès 95 € concerne le remplacement standard d’un appareil sur un point existant, hors fournitures.</li>
<li>Pour les interventions au taux horaire, le temps passé sur place est facturé au prorata, sans arrondi à l’heure supérieure.</li>
<li>Si l’accès, le support ou le câblage impose des travaux supplémentaires, leur coût est précisé dans le devis avant intervention.</li>
<li>Tout supplément est soumis à votre accord écrit préalable.</li>
</ul>
</div>
<div class="stack">
<div class="table-frame"><table>
<thead><tr><th scope="col">Déplacement depuis Malafretaz</th><th scope="col">Montant</th></tr></thead>
<tbody>
{lignes_dep}
</tbody>
</table></div>
<p class="note">Distance par la route, en aller simple. Les frais hors zone sont détaillés par écrit avant votre accord.</p>
</div>
</div>
</section>

<section class="section tint">
<div class="wrap">
<div class="section-title"><h2>Bon à savoir</h2></div>
<div class="grid">
<article class="card"><span class="rule"></span><h3>Devis gratuit</h3><p>Main-d’œuvre, fournitures et déplacement éventuel sont détaillés avant tout engagement.</p></article>
<article class="card"><span class="rule"></span><h3>Validité du devis</h3><p>30 jours à compter de son émission.</p></article>
<article class="card"><span class="rule"></span><h3>TVA non applicable</h3><p>Franchise en base de TVA, article 293 B du CGI : aucune TVA ne s'ajoute au devis, le prix annoncé est le prix payé.</p></article>
<article class="card"><span class="rule"></span><h3>Fournitures</h3><p>Matériel professionnel ou fourni par vous, chiffré au devis.</p></article>
<article class="card"><span class="rule"></span><h3>Petites interventions</h3><p>Une prestation seule est possible : indiquez la commune et le besoin.</p></article>
<article class="card"><span class="rule"></span><h3>Travaux regroupés</h3><p>Listez plusieurs petits travaux dans la même demande pour un seul passage.</p></article>
</div>
</div>
</section>

<section class="section">
<div class="wrap">
<div class="section-title"><h2>Questions sur les tarifs</h2></div>
<div class="faq">
{faq_html}
</div>
</div>
</section>

<section class="section tint">
<div class="wrap">
<aside class="callout">
<h2>Un montant à vérifier ?</h2>
<p>Décrivez la prestation et la commune : je vous confirme le prix et le déplacement avant l’intervention.</p>
<div class="actions"><a class="btn" href="{DEVIS_URL}">Demander un devis</a><a class="btn outline" href="tel:{TEL}">{TEL_AFFICHE}</a><a class="btn outline" href="mailto:{MAIL}">Écrire un e-mail</a></div>
</aside>
</div>
</section>"""

    main_html = main_html.replace(" : ", "\u00a0: ")

    html = shell(
        title="Tarifs et déplacements — UNGÉLEC, électricien à Malafretaz",
        description=(
            "Tarifs UNGÉLEC : électricité 70 €/h, bricolage 50 €/h, prise dès 95 €, "
            "recherche de panne 135 €. Déplacement offert jusqu’à 30 km par la route, devis gratuit."
        ),
        canonical=f"{BASE}tarifs.html",
        main=main_html,
        jsonld=json.dumps(jsonld, ensure_ascii=False, indent=1),
    )
    (ROOT / "tarifs.html").write_text(html, encoding="utf-8", newline="\r\n")
    print(f"tarifs.html : {len(html)} caractères")


if __name__ == "__main__":
    main()
