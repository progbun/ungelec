#!/usr/bin/env python3
"""Génère tarifs.html dans la charte v50, à partir des montants de index.html.

Usage : python scripts/gen_tarifs.py
"""
import json
import re
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from gen_layout import HEADER_SECONDAIRE, header_pour
from partials import MAIL, TEL, TEL_AFFICHE, WHATSAPP, shell
from jsonld_business import business
from sync_commercial import mark

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://ungelec.fr/"
DEVIS_URL = "/#contact"
ZONE_URL = "/#zone"

CATEGORIES = [
    ("tarifs-electricite", "Électricité", [
        ("Taux horaire", "70 € / h"),
        ("Remplacement standard d’une prise ou d’un interrupteur sur point existant, pose seule (hors fournitures) — premier point", "95&nbsp;€"),
        ("Point standard supplémentaire en pose seule, même visite et même adresse", "55&nbsp;€ / point"),
        ("Interrupteur ou prise, fourni et posé (appareillage standard Legrand) sur point existant", "dès 110&nbsp;€ / point, sans dégressivité"),
        ("Recherche de panne électrique", "135 € forfait jusqu’à 2 h, puis 70 € /h au prorata après accord"),
        ("Création ou modification de circuit, réparation imprévue, accès complexe", "Sur devis"),
        ("Tableau, mise en sécurité, rénovation, circuit spécialisé", "Sur devis"),
    ], ''),
    ("tarifs-recharge", "Borne de recharge et prise renforcée", [
        ("Prise renforcée fournie et posée&nbsp;— 16&nbsp;A, recharge jusqu’à 3,7&nbsp;kW, protection différentielle dédiée (NF C 15-100-7-722) et câble de liaison jusqu’à 5&nbsp;m compris, tableau accessible et tracé simple. Au-delà de 5&nbsp;m ou reprise du tableau&nbsp;: devis gratuit avant accord", "dès 699&nbsp;€"),
        ("Pose seule — borne réglable fournie par vos soins, livrée réglée et verrouillée à 16&nbsp;A (3,7&nbsp;kW), circuit et protections adaptés, câble jusqu’à 5&nbsp;m compris. Au-delà de 5&nbsp;m&nbsp;: 12&nbsp;€ par mètre en cheminement simple. Reprise du tableau, tranchée, différentiel type&nbsp;B&nbsp;: sur devis", "dès 650&nbsp;€"),
        ("Borne fournie et posée — borne réglable et verrouillée à 16&nbsp;A (3,7&nbsp;kW), protections NF C 15-100-7-722 et câble jusqu’à 5&nbsp;m compris, puis 12&nbsp;€ par mètre. Prix selon le modèle, après visite technique et devis gratuit", "Sur devis"),
    ], '<p class="note">Déplacement offert jusqu’à 30&nbsp;km. Prix nets, TVA non applicable — article L. 233-3 du CIBS. <a href="recharge-electrique.html">Temps de charge et périmètre détaillé</a>. <a href="recharge-electrique.html#reglementation-2027">Nouvelles exigences de recharge au 1er janvier 2027</a>.</p>'
    '<p class="note">Circuit de borne préparé pour une évolution à 32 A, avec protection 40 A et différentiel dédié si la notice et l’installation le permettent ; borne verrouillée à 16 A (3,7 kW). <strong>Normes :</strong> installation selon NF C 15-100-7-722. Depuis le 1er janvier 2027, les nouveaux points de recharge privés ou rénovés en mode 3 doivent respecter EN ISO 15118-20:2022 (règlement délégué UE 2025/656). La puissance totale ne dépasse pas 3,7 kW. Une borne nominale de 7,4 kW peut être étudiée uniquement si le fabricant documente un verrouillage à 16 A (3,7 kW) conforme aux exigences réglementaires applicables. Aucun passage à 7,4 kW n’est compris. Une borne déjà posée reste utilisable ; une prise renforcée n’est pas concernée par cette exigence de communication. Le matériel proposé est choisi conforme à la date de la pose.</p>'),
    ("tarifs-domotique", "Domotique et maison connectée", [
        ("Ampoules, prises, capteurs, scénarios et applications associés", "Sur devis"),
        ("Intégration multi-équipements ou reprise complète après changement de box", "Sur devis"),
    ], ''),
    ("tarifs-cameras", "Caméras, interphones et capteurs", [
        ("Pose et configuration d’une caméra ou d’un détecteur", "Sur devis"),
        ("Remplacement d’un interphone ou d’un visiophone existant", "Sur devis"),
        ("Installation complète avec câblage et réglage des alertes", "Sur devis"),
    ], ''),
    ("tarifs-fourreau", "Fourreau télécom bloqué", [
        ("Repérage du blocage", "169 € jusqu’à 1 h 30"),
        ("Repérage et débouchage simple, au même passage", "249 € au total jusqu’à 2 h"),
    ], ''),
    ("tarifs-informatique", "Aide informatique", [
        ("Assistance à domicile (minimum 95 €, déplacement inclus)", "50 € / h"),
        ("Assistance à distance, sans minimum ni déplacement", "50 € / h"),
    ], ''),
    ("tarifs-bricolage", "Petit bricolage", [
        ("Taux horaire", "50 € / h"),
        ("Minimum d’intervention en petit bricolage et multiservices (déplacement inclus, un seul déplacement par visite)", "95&nbsp;€"),
        ("Montage de mobilier en kit", "dès 60 € par meuble"),
        ("Suspension de TV sur support fourni", "dès 90 €, jusqu’à 1 h 30"),
        ("Fixation de miroir ou de tableau", "dès 55 €"),
        ("Réfection de joint de silicone (douche, cuisine)", "dès 90 € par zone"),
        ("Remplacement de poignée ou de serrure en porte existante", "dès 95 € (hors fournitures)"),
        ("Réglage de porte coulissante", "dès 75 €"),
        ("Pose de moustiquaire", "dès 45 € par fenêtre (hors fournitures)"),
        ("Débouchage de siphon ou d’évier", "dès 89 €"),
        ("Installation d’électroménager (four, micro-ondes encastrable, hotte)", "dès 90 €"),
    ], '<p class="note">Les tarifs unitaires inférieurs à 95 € ne constituent pas le prix d’une intervention isolée : le minimum applicable au petit bricolage et aux multiservices reste de 95 €, déplacement inclus.</p>'),
]


DEPLACEMENTS = [
    ("Jusqu’à 30 km par la route", "Offert"),
    ("Plus de 30 km et jusqu’à 40 km", "25 €"),
    ("Plus de 40 km et jusqu’à 50 km", "45 €"),
    ("Au-delà de 50 km", "Sur devis"),
]

# Offres structurées (JSON-LD) : prix nets affichés, aucun taux de TVA.
OFFERS_JSONLD = [
    {
        "@type": "Offer",
        "name": "Remplacement standard d’une prise ou d’un interrupteur sur point existant, pose seule — premier point",
        "price": "95.00",
        "priceCurrency": "EUR",
        "itemOffered": {"@type": "Service", "name": "Remplacement standard d’un point en pose seule"},
    },
    {
        "@type": "Offer",
        "name": "Point standard supplémentaire en pose seule — même visite et même adresse",
        "price": "55.00",
        "priceCurrency": "EUR",
        "itemOffered": {"@type": "Service", "name": "Point standard supplémentaire en pose seule"},
    },
    {
        "@type": "Offer",
        "name": "Fourniture et pose d’un appareillage standard (Legrand) sur point existant",
        "price": "110.00",
        "priceCurrency": "EUR",
        "priceSpecification": {
            "@type": "PriceSpecification",
            "minPrice": "110.00",
            "priceCurrency": "EUR",
        },
        "itemOffered": {"@type": "Service", "name": "Remplacement standard fourni et posé"},
    },
    {
        "@type": "Offer",
        "name": "Main-d’œuvre électricité au temps passé",
        "price": "70.00",
        "priceCurrency": "EUR",
        "eligibleQuantity": {"@type": "QuantitativeValue", "unitCode": "HUR"},
        "itemOffered": {"@type": "Service", "name": "Électricité générale et dépannage"},
    },
    {
        "@type": "Offer",
        "name": "Main-d’œuvre petit bricolage au temps passé",
        "price": "50.00",
        "priceCurrency": "EUR",
        "eligibleQuantity": {"@type": "QuantitativeValue", "unitCode": "HUR"},
        "itemOffered": {"@type": "Service", "name": "Petits travaux et multiservices"},
    },
    {
        "@type": "Offer",
        "name": "Recherche de panne électrique — forfait jusqu’à 2 h",
        "price": "135.00",
        "priceCurrency": "EUR",
        "itemOffered": {"@type": "Service", "name": "Recherche de panne électrique"},
    },
    {
        "@type": "Offer",
        "name": "Minimum d’intervention en petit bricolage et multiservices, déplacement inclus",
        "price": "95.00",
        "priceCurrency": "EUR",
        "itemOffered": {"@type": "Service", "name": "Minimum d’intervention en petit bricolage et multiservices par visite"},
    },
]

FAQ = [
    (
        "Les prix affichés sont-ils définitifs ?",
        "Ce sont des montants indicatifs de main-d’œuvre. Le devis écrit, établi après description du besoin et examen du chantier, fixe le prix applicable avant tout accord.",
    ),
    (
        "Les prix sont-ils nets de TVA ?",
        "Oui. Les montants affichés sont des prix nets : TVA non applicable — article L. 233-3 du CIBS (franchise en base). Aucune taxe n’est ajoutée au devis : le montant affiché est le prix payé.",
    ),
    (
        "Le matériel est-il compris ?",
        "Non, sauf mention contraire. Les fournitures éventuelles sont chiffrées à part. Si vous avez déjà du matériel, indiquez les références pour vérifier sa compatibilité.",
    ),
    (
        "Plusieurs prises ou interrupteurs à remplacer lors de la même visite ?",
        "Le premier point standard est à 95 € en pose seule, hors fournitures. Chaque point standard supplémentaire, dans la même visite et à la même adresse, est à 55 €. Hors création ou modification de circuit, réparation imprévue ou accès complexe : sur devis. Le fourni-posé standard reste à 110 € par point, sans dégressivité.",
    ),
    (
        "Comment est facturé le déplacement ?",
        "Il est offert jusqu’à 30 km par la route en aller simple depuis Malafretaz. Bourg-en-Bresse se situe à environ 16 km. Pour Mâcon, la gratuité dépend de l’adresse réelle (environ 27 km jusqu’au centre) : elle est confirmée sur la carte, zone détaillée sur la page Zone. De plus de 30 à 40 km, le déplacement est de 25 € ; de plus de 40 à 50 km, de 45 € ; au-delà de 50 km, il est chiffré sur devis. Un seul déplacement est compté par visite. En petit bricolage et multiservices ainsi qu’en assistance informatique à domicile, le minimum d’intervention de 95 € le comprend ; en électricité, il n’y a pas de minimum.",
    ),
    (
        "Comment est facturé le temps passé ?",
        "Pour les interventions au taux horaire (électricité 70 €/h, petit bricolage 50 €/h), le temps passé sur place est facturé au prorata, sans arrondi à l’heure supérieure. Le forfait de recherche de panne est de 135 € jusqu’à 2 h ; au-delà, le temps supplémentaire est facturé au prorata à 70 €/h, après votre accord.",
    ),
    (
        "Le devis est-il payant ?",
        "Non, l’établissement du devis est gratuit. Il détaille la main-d’œuvre, les fournitures et le déplacement éventuel.",
    ),
]


def main() -> None:
    blocs = []
    entete = '<thead><tr><th scope="col">Prestation</th><th scope="col">Montant indicatif</th></tr></thead>\n'
    for i, (cid, titre, rows, note) in enumerate(CATEGORIES):
        corps = "\n".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in rows)
        blocs.append(
            f'<article id="{cid}">\n<h3>{titre}</h3>\n'
            f'<div class="table-frame tarifs"><table>\n'
            f'{entete if i == 0 else ""}'
            f'<tbody>\n{corps}\n</tbody>\n</table></div>\n{note}</article>'
        )
    categories = "\n".join(blocs)
    lignes_dep = "\n".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in DEPLACEMENTS)
    faq_html = "\n".join(
        f"<details><summary>{q}</summary><p>{r}</p></details>" for q, r in FAQ
    )

    jsonld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                # Bloc #business canonique (scripts/jsonld_business.py) + catalogue de prix.
                **business(),
                "hasOfferCatalog": {
                    "@type": "OfferCatalog",
                    "name": "Tarifs UNGÉLEC — prix nets, TVA non applicable — article L. 233-3 du CIBS",
                    "itemListElement": OFFERS_JSONLD,
                },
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

    main_html = f"""<div class="wrap"><nav class="crumbs" aria-label="Fil d’Ariane"><a href="/">Accueil</a> <span aria-hidden="true">›</span> <span aria-current="page">Tarifs</span></nav></div>
<section class="section">
<div class="wrap split">
<div class="stack">
<h1>Tarifs et déplacements</h1>
<p class="lead">Des montants de main-d’œuvre nets de TVA, annoncés avant l’intervention, hors fournitures précisées au devis. Le devis est gratuit et le déplacement est offert jusqu’à 30 km par la route depuis Malafretaz. Bourg-en-Bresse se situe à environ 16 km ; pour Mâcon, la gratuité dépend de l’adresse réelle.</p>
<div class="actions">
<a class="btn" href="{DEVIS_URL}">Demander un devis</a>
<a class="btn outline" href="tel:{TEL}">{TEL_AFFICHE}</a>
<a class="btn whatsapp" href="{WHATSAPP}" target="_blank" rel="noopener">WhatsApp</a>
</div>
</div>
<aside class="callout">
<h2>Déplacement offert</h2>
<p>Jusqu’à 30 km par la route en aller simple depuis Malafretaz. Bourg-en-Bresse se situe à environ 16 km ; pour Mâcon, la gratuité dépend de l’adresse réelle, confirmée sur la carte (zone détaillée sur la page Zone).</p>
<p>Au-delà de 30 km, consultez le barème ci-dessous. Un seul déplacement est compté par visite. Le montant est confirmé par écrit avant accord.</p>
<div class="actions"><a class="btn" href="{ZONE_URL}">Voir la zone</a></div>
</aside>
</div>
</section>

<section class="section tint" id="prestations">
<div class="wrap">
<div class="section-title"><h2>Prestations</h2><a href="/#services">Détail des prestations</a></div>
<p class="lead">Les tarifs sont regroupés par catégorie de prestation. Les montants sont indicatifs et concernent la main-d’œuvre, sauf mention contraire ; le devis écrit fixe le prix applicable.</p>
<div class="stack">
{categories}
</div>
</div>
</section>

<section class="section">
<div class="wrap split">
<div class="stack">
<h2>Comment le prix est établi</h2>
<ul>
<li>L’établissement du devis est gratuit.</li>
<li>Les prix affichés sont des prix nets de main-d’œuvre ; les fournitures éventuelles sont chiffrées à part, sauf pour la recharge véhicule électrique où la prise ou la borne est comprise dans la ligne.</li>
<li>Prix nets : TVA non applicable — article L. 233-3 du CIBS (franchise en base). Aucune taxe n’est ajoutée au devis : le montant affiché est le prix payé.</li>
<li>En petit bricolage et multiservices ainsi qu’en assistance informatique à domicile, le minimum d’intervention est de 95 €, déplacement inclus, pour une visite à une adresse donnée. En électricité, il n’y a pas de minimum : seuls les forfaits et taux affichés s’appliquent. Un seul déplacement est compté par visite.</li>
<li>Remplacement standard d’un appareil sur point existant en pose seule, hors fournitures : 95 € pour le premier point, puis 55 € par point standard supplémentaire dans la même visite et à la même adresse. Hors création ou modification de circuit, réparation imprévue ou accès complexe : sur devis.</li>
<li>Fourni-posé standard (appareillage Legrand) sur point existant : dès 110 € par point, sans dégressivité.</li>
<li>Le forfait de recherche de panne électrique est de 135 € jusqu’à 2 h. Au-delà, le temps supplémentaire est facturé au prorata à 70 €/h, après votre accord.</li>
<li>Pour les interventions au taux horaire (électricité 70 €/h, petit bricolage 50 €/h), le temps passé sur place est facturé au prorata, sans arrondi à l’heure supérieure.</li>
<li>Si l’accès, le support ou le câblage impose des travaux supplémentaires, leur coût est précisé dans le devis avant intervention.</li>
<li>Tout supplément est soumis à votre accord écrit préalable.</li>
</ul>
<p class="note">Exemples de pose seule, à 30 km ou moins, même visite et même adresse, hors fournitures : 1 point 95 €, 2 points 150 €, 3 points 205 €, 5 points 315 €. Un second passage à une autre date constitue une autre visite, facturée selon le même principe.</p>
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
<article class="card"><span class="rule"></span><h3>TVA non applicable</h3><p>TVA non applicable — article L. 233-3 du CIBS (franchise en base) : les montants sont des prix nets, aucune TVA ne s’ajoute au devis.</p></article>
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
    # Tarifs insecables (S09) : un nombre et son € ne se coupent pas en fin de
    # ligne sur mobile. 320 px : sans cette normalisation, « 1 590 € » devient
    # « 1 / 590 € » et « 95 € » devient « 95 / € ».
    main_html = re.sub(r"(\d) €", r"\1&nbsp;€", main_html)
    main_html = re.sub(r"(\d) (\d{3})&nbsp;€", r"\1&nbsp;\2&nbsp;€", main_html)

    html = shell(
        title="Tarifs et déplacements — UNGÉLEC, électricien à Malafretaz",
        description=(
            "Tarifs UNGÉLEC, prix nets : électricité 70 €/h, bricolage 50 €/h, pose seule 95 € puis 55 € par point, "
            "fourni-posé dès 110 €/point, panne 135 €. Déplacement offert 30 km, devis gratuit."
        ),
        canonical=f"{BASE}tarifs.html",
        main=main_html,
        jsonld=json.dumps(jsonld, ensure_ascii=False, indent=1),
    )
    # Même mécanisme que les autres générateurs (scripts/gen_layout.py, header_pour) :
    # l'ancre active « Tarifs » du header commun porte aria-current="page".
    # Sans cela, rejouer ce générateur supprimait l'attribut et cassait l'idempotence.
    html = html.replace(HEADER_SECONDAIRE, header_pour("tarifs.html"))
    html = mark(html)
    (ROOT / "tarifs.html").write_text(html, encoding="utf-8", newline="\r\n")
    print(f"tarifs.html : {len(html)} caractères")


if __name__ == "__main__":
    main()
