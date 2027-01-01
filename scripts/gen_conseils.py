"""Rubrique Conseils (site-new#41, lot S05) : 4 guides pratiques sources.

Genere conseils.html (sommaire) et quatre guides conseil-*.html. Les sources
sont officielles et datees (Service-Public, Legifrance, Arcep,
economie.gouv.fr, Advenir) ; aucun montant, delai ou obligation n'est avance
sans source. Les seuls prix cites sont ceux deja publies sur tarifs.html et
recharge-electrique.html.

Usage : python scripts/gen_conseils.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "scripts"))

from jsonld_business import BUSINESS_ID, business  # noqa: E402
from partials import shell  # noqa: E402
from gen_layout import HEADER_SECONDAIRE, header_pour  # noqa: E402

BASE = "https://ungelec.fr/"
DATE_LISIBLE = "21 décembre 2026"
DATE_ISO = "2026-12-21"

# Sources officielles consultees le 21 decembre 2026. Le libelle porte la date
# de verification publiee par la source (ou la date de consultation a defaut).
SRC_F2533 = (
    "Service-Public.fr, « Doit-on signer un devis ou un contrat avant de faire "
    "réaliser des travaux dans son logement ? » (fiche F2533), vérifié le 16 octobre 2026",
    "https://www.service-public.gouv.fr/particuliers/vosdroits/F2533",
    "16 octobre 2026",
)
SRC_ARRETE_2017 = (
    "Légifrance, arrêté du 24 janvier 2017 relatif à la publicité des prix des prestations "
    "de dépannage, de réparation et d'entretien dans le secteur du bâtiment et de "
    "l'équipement de la maison, articles 2 et 4 (en vigueur depuis le 1er avril 2017)",
    "https://www.legifrance.gouv.fr/loda/article_lc/LEGIARTI000033959893",
    "depuis le 1er avril 2017",
)
SRC_F18692 = (
    "Service-Public.fr, « Diagnostic immobilier : état de l'installation intérieure "
    "d'électricité » (fiche F18692), vérifié le 17 septembre 2026",
    "https://www.service-public.gouv.fr/particuliers/vosdroits/F18692",
    "17 septembre 2026",
)
SRC_F35578 = (
    "Service-Public.fr, « Impôt sur le revenu - Installation de bornes de charge pour "
    "véhicule électrique (crédit d'impôt) » (fiche F35578), vérifié le 15 avril 2026",
    "https://www.service-public.gouv.fr/particuliers/vosdroits/F35578",
    "15 avril 2026",
)
SRC_ARCEP = (
    "Arcep, « Je suis éligible à la fibre optique, comment m'abonner ? », "
    "fiche pratique mise à jour le 9 juillet 2026",
    "https://www.arcep.fr/mes-demarches-et-services/consommateurs/fiches-pratiques/"
    "je-suis-eligible-a-la-fibre-optique-comment-mabonner.html",
    "9 juillet 2026",
)
SRC_AIDE_FIBRE = (
    "economie.gouv.fr, « FAQ - Aide à la réalisation des travaux en domaine privé pour le "
    "raccordement à un réseau en fibre optique » (aide expérimentale jusqu'au 31 janvier 2027)",
    "https://www.economie.gouv.fr/treshautdebit/faq-aide-la-realisation-des-travaux-en-"
    "domaine-prive-pour-le-raccordement-un-reseau-en-fibre-optique",
    "consultée le 21 décembre 2026",
)
SRC_ADVENIR = (
    "Advenir (Avere-France), « Immeuble collectif — montants d'aide des primes »",
    "https://advenir.mobi/immeuble-collectif/",
    "consultée le 21 décembre 2026",
)

GUIDES = [
    {
        "fichier": "conseil-prix-electricien-ain.html",
        "titre": "Prix d'un électricien dans l'Ain : lire un devis",
        "nav": "Prix d'un électricien",
        "h1": "Prix d'un électricien dans l'Ain : comment lire un devis",
        "resume": "Déplacement, main-d'œuvre, fournitures, validité : ce qu'un devis "
                  "d'électricien doit indiquer et les questions à poser avant de signer.",
    },
    {
        "fichier": "conseil-fourreau-bouche-fibre.html",
        "titre": "Fourreau bouché : que faire après un échec fibre",
        "nav": "Fourreau bouché et fibre",
        "h1": "Fourreau bouché : que faire après un échec de raccordement fibre",
        "resume": "Attestation d'échec, responsabilité des infrastructures privées et aide "
                  "de l'État : les étapes avant de faire rétablir le passage de la fibre.",
    },
    {
        "fichier": "conseil-mise-aux-normes-electrique.html",
        "titre": "Mise aux normes électrique : obligatoire ou non ?",
        "nav": "Mise aux normes électrique",
        "h1": "Mise aux normes électrique : obligatoire ou non pour un logement ancien ?",
        "resume": "Diagnostic électricité à la vente et à la location, validité, points "
                  "contrôlés : ce que la réglementation demande vraiment.",
    },
    {
        "fichier": "conseil-budget-borne-recharge.html",
        "titre": "Budget d'une borne de recharge : aides et budget",
        "nav": "Budget borne de recharge",
        "h1": "Budget d'une borne de recharge à domicile : ce qui reste à votre charge",
        "resume": "Postes de dépense, crédit d'impôt supprimé pour les dépenses 2026, prime "
                  "Advenir en immeuble collectif et montants de départ publiés.",
    },
]

SOURCES_HUB = [SRC_F2533, SRC_F18692, SRC_F35578, SRC_ARCEP, SRC_AIDE_FIBRE, SRC_ADVENIR]


def crumb_html(guide: dict | None) -> str:
    if guide is None:
        return (
            '<div class="wrap"><nav class="crumbs" aria-label="Fil d’Ariane">'
            '<a href="/">Accueil</a> <span aria-hidden="true">›</span> '
            '<span aria-current="page">Conseils</span></nav></div>'
        )
    return (
        '<div class="wrap"><nav class="crumbs" aria-label="Fil d’Ariane">'
        '<a href="/">Accueil</a> <span aria-hidden="true">›</span> '
        '<a href="conseils.html">Conseils</a> <span aria-hidden="true">›</span> '
        f'<span aria-current="page">{guide["nav"]}</span></nav></div>'
    )


def breadcrumb_ld(elements: list[tuple[str, str]]) -> dict:
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i, "name": nom, "item": url}
            for i, (nom, url) in enumerate(elements, 1)
        ],
    }


def sources_html(sources: list[tuple[str, str, str]]) -> str:
    lignes = "\n".join(
        f'<li><a href="{url}" rel="noopener">{label}</a> — source datée : {date}.</li>'
        for label, url, date in sources
    )
    return f'<ul class="list">\n{lignes}\n</ul>'


def bloc_auteur() -> str:
    return (
        '<p class="note">Rédigé par Bunly Ung, électricien indépendant à Malafretaz (01340), '
        f'éditeur du site ungelec.fr. Mis à jour le {DATE_LISIBLE}. '
        'Les sources officielles sont citées et datées en fin d’article ; ce contenu est '
        'informatif et ne remplace pas un diagnostic sur place. '
        '<a href="mentions-legales.html">Mentions légales</a>.</p>'
    )


def bloc_voir_aussi(liens: list[tuple[str, str]]) -> str:
    items = "".join(f'<li><a href="{href}">{texte}</a></li>' for href, texte in liens)
    return (
        '<section class="section tint"><div class="wrap prose">'
        '<h2>Voir aussi</h2>'
        f'<ul class="list">{items}</ul>'
        '</div></section>'
    )


def bloc_sources(sources: list[tuple[str, str, str]]) -> str:
    return (
        '<section class="section tint"><div class="wrap prose">'
        '<h2>Sources</h2>'
        f'{sources_html(sources)}'
        f'<p class="note">Dernière vérification de ces sources : {DATE_LISIBLE}. '
        'Ce guide est mis à jour lorsque les textes ou les dispositifs cités changent.</p>'
        '</div></section>'
    )


def bloc_cta(texte: str) -> str:
    return (
        '<section class="section"><div class="wrap">'
        '<aside class="callout">'
        f'<h2>{texte}</h2>'
        '<p>Décrivez la situation et la commune : vous recevez un montant et les conditions '
        'par écrit avant tout engagement.</p>'
        '<div class="actions"><a class="btn" href="/#contact">Demander un devis gratuit</a>'
        '<a class="btn outline" href="tarifs.html">Voir les tarifs</a></div>'
        '</aside></div></section>'
    )


# --------------------------------------------------------------------------
# Contenu des guides
# --------------------------------------------------------------------------

MAIN_PRIX = f"""
{crumb_html(GUIDES[0])}
<section class="section"><div class="wrap prose">
<p class="eyebrow">UNGÉLEC · Conseil pratique</p>
<h1>{GUIDES[0]['h1']}</h1>
<p class="lead">Un devis d’électricien se compare poste par poste : déplacement, main-d’œuvre, fournitures et validité. Pour une prestation de dépannage, de réparation ou d’entretien en électricité, la remise d’un devis écrit est obligatoire.</p>
{bloc_auteur()}
<h2>Ce qu’un devis doit obligatoirement indiquer</h2>
<p>La fiche Service-Public F2533, vérifiée le 16 octobre 2026, liste les prestations de dépannage, de réparation et d’entretien pour lesquelles un devis est obligatoire, dont l’électricité. L’arrêté du 24 janvier 2017 fixe les mentions du devis. Un devis complet comporte&nbsp;:</p>
<ul class="list">
<li>la date de rédaction, le nom et l’adresse de l’entreprise, le nom du client et le lieu d’exécution&nbsp;;</li>
<li>la nature exacte des réparations et le décompte détaillé de chaque prestation en quantité et prix unitaire&nbsp;;</li>
<li>le taux horaire de main-d’œuvre toutes taxes comprises et la manière de décompter le temps estimé&nbsp;;</li>
<li>les frais de déplacement éventuels&nbsp;;</li>
<li>la somme globale à payer hors taxes et toutes taxes comprises, avec le taux de TVA&nbsp;;</li>
<li>la durée de validité de l’offre et l’indication du caractère payant ou gratuit du devis.</li>
</ul>
<p class="note">Franchise en base de TVA&nbsp;: un professionnel qui en relève porte la mention «&nbsp;TVA non applicable, article L. 233-3 du CIBS&nbsp;». Aucune TVA ne s’ajoute alors au montant. C’est le cas d’UNGÉLEC&nbsp;: les montants publiés sont des prix nets, montant final à payer.</p>
<h2>Comparer quatre postes suffit souvent</h2>
<ol class="list">
<li><strong>Le déplacement.</strong> Est-il compté une seule fois par visite, ou à chaque passage&nbsp;? Quel est le montant au-delà de la zone incluse&nbsp;?</li>
<li><strong>La main-d’œuvre.</strong> Forfait, taux horaire, temps forfaitisé&nbsp;: le mode de décompte change le prix final, surtout quand la recherche dure.</li>
<li><strong>Les fournitures.</strong> Sont-elles comprises, détaillées au prix unitaire, ou fournies par vous&nbsp;?</li>
<li><strong>Les conditions.</strong> Devis gratuit ou payant, durée de validité, modalités de paiement et d’éventuelle reprise.</li>
</ol>
<p>Deux devis au même prix ne couvrent pas forcément la même chose. Un devis clair permet de comparer ligne à ligne plutôt que sur un total.</p>
<h2>Comment UNGÉLEC construit ses montants</h2>
<p>La grille publiée sur la page <a href="tarifs.html">Tarifs et déplacements</a> détaille les seuls montants pratiqués&nbsp;: électricité 70&nbsp;€&nbsp;/&nbsp;h, petit bricolage 50&nbsp;€&nbsp;/&nbsp;h au prorata, minimum d’intervention de 95&nbsp;€ déplacement inclus uniquement en petit bricolage et multiservices (aucun minimum en électricité), déplacement offert jusqu’à 30&nbsp;km par la route depuis Malafretaz. S’y ajoutent les forfaits&nbsp;: remplacement standard d’une prise ou d’un interrupteur sur point existant en pose seule (95&nbsp;€ le premier point, puis 55&nbsp;€ par point standard supplémentaire dans la même visite, hors fournitures), fourni-posé standard dès 110&nbsp;€ par point, recherche de panne 135&nbsp;€ jusqu’à 2&nbsp;h puis 70&nbsp;€/h au prorata du temps supplémentaire après votre accord. Le devis est gratuit et valable 30 jours.</p>
<h2>Trois questions à poser avant de signer</h2>
<ul class="list">
<li>«&nbsp;Le déplacement est-il compté une fois par visite&nbsp;?&nbsp;»</li>
<li>«&nbsp;Le temps est-il au forfait ou décompté à l’heure, et sur quelle base&nbsp;?&nbsp;»</li>
<li>«&nbsp;Le devis est-il gratuit, jusqu’à quand reste-t-il valable, et que se passe-t-il si l’intervention révèle autre chose&nbsp;?&nbsp;»</li>
</ul>
<p>Décrivez précisément la panne ou le travail, avec deux ou trois photos si possible&nbsp;: le devis gagne en exactitude.</p>
</div></section>
{bloc_cta('Un devis à comparer ou à demander&nbsp;?')}
{bloc_voir_aussi([
    ('tarifs.html', 'Tarifs et déplacements : la grille complète'),
    ('depannage-electrique.html', 'Dépannage électrique : forfait 135 € jusqu’à 2 h'),
    ('conseil-mise-aux-normes-electrique.html', 'Mise aux normes électrique : obligatoire ou non ?'),
    ('conseils.html', 'Tous les conseils pratiques'),
])}
{bloc_sources([SRC_F2533, SRC_ARRETE_2017])}
"""

MAIN_FOURREAU = f"""
{crumb_html(GUIDES[1])}
<section class="section"><div class="wrap prose">
<p class="eyebrow">UNGÉLEC · Conseil pratique</p>
<h1>{GUIDES[1]['h1']}</h1>
<p class="lead">Quand le raccordement fibre échoue parce qu’un fourreau est bouché sur votre terrain privé, l’opérateur délivre une attestation d’échec. Les infrastructures privées sont à votre charge, et une aide de l’État cofinance les travaux complexes jusqu’au 31 janvier 2027.</p>
{bloc_auteur()}
<h2>Qui est responsable de quoi&nbsp;?</h2>
<p>La fiche pratique de l’Arcep, mise à jour le 9 juillet 2026, distingue deux domaines. Dans les limites de la propriété privée, c’est au propriétaire de mettre à disposition les infrastructures (fourreaux, poteaux, goulottes) permettant le passage de la fibre&nbsp;: les travaux sont à sa charge. Le technicien de l’opérateur peut réutiliser les fourreaux et goulottes existants, fixer la fibre le long des murs, percer ou tirer un câble aérien. Il ne peut pas, par exemple, creuser une tranchée dans le jardin&nbsp;: cela relève d’une entreprise de travaux.</p>
<p>L’Arcep rappelle aussi un point souvent négligé&nbsp;: le câble cuivre du réseau ADSL ne doit pas être retiré avant que la fibre soit posée. En cas de nouvel échec, vous seriez alors sans accès internet.</p>
<h2>Étape 1 — demander l’attestation d’échec de raccordement</h2>
<p>Selon la FAQ du Gouvernement sur l’aide en domaine privé, lorsque le technicien constate un échec du raccordement, même après une seconde tentative, il délivre une attestation d’échec de raccordement, transmise par votre opérateur. C’est ce document qui permet de qualifier le blocage et de déposer une demande d’aide ou de lancer les travaux.</p>
<h2>Étape 2 — faire constater le blocage</h2>
<p>Un fourreau peut être bouché par un bouchon, des racines, un écrasement ou une gaine mal posée. Le constat sur place (passage d’une aiguille, inspection du regard ou de la chambre de tirage) détermine si un débouchage suffit ou si le fourreau doit être remplacé. Avant tout terrassement, faites vérifier par l’entreprise la présence d’autres réseaux (électricité, gaz, eau, télécom) afin d’intervenir sans risque.</p>
<h2>Étape 3 — vérifier si une aide s’applique</h2>
<p>Le Gouvernement a mis en place une aide expérimentale qui cofinance les travaux de raccordement à la fibre identifiés comme complexes, réalisés par une entreprise choisie par le particulier ou la TPE sur son domaine privé. Elle est soumise à des conditions d’éligibilité (notamment selon la situation du particulier ou de la TPE), dont une attestation d’échec délivrée par l’opérateur, et la demande se fait auprès de l’Agence de services et de paiement (ASP). La FAQ d’economie.gouv.fr consultée le 21 décembre 2026 indique que cette aide est disponible jusqu’au 31 janvier 2027&nbsp;: si vous êtes concerné, ne repoussez pas le dossier.</p>
<h2>Étape 4 — rétablir le passage, puis redemander le raccordement</h2>
<p>Une fois le fourreau débouché ou remplacé et le cuivre toujours en place, signalez les travaux à votre opérateur et redemandez un rendez-vous de raccordement. Conservez les factures et l’attestation d’échec pour le dossier d’aide.</p>
<h2>Ce que UNGÉLEC peut faire</h2>
<p>La prestation <a href="fourreau-telecom.html">fourreau télécom bloqué</a> couvre le repérage de l’obstacle (169&nbsp;€) et le débouchage simple (249&nbsp;€ au total si le débouchage est possible). Si le fourreau est cassé ou si un terrassement est nécessaire, le débouchage simple n’est pas réalisable dans ce cadre&nbsp;: seul le repérage est facturé et les travaux lourds sont hors périmètre et nécessitent un professionnel compétent. Les montants pratiqués figurent sur la page <a href="tarifs.html">Tarifs et déplacements</a>.</p>
</div></section>
{bloc_cta('Fourreau bouché à votre adresse&nbsp;?')}
{bloc_voir_aussi([
    ('fourreau-telecom.html', 'Fourreau télécom bloqué : repérage et débouchage'),
    ('electricite.html', 'Électricité générale : les prestations UNGÉLEC'),
    ('conseil-prix-electricien-ain.html', 'Prix d’un électricien dans l’Ain : comment lire un devis'),
    ('conseils.html', 'Tous les conseils pratiques'),
])}
{bloc_sources([SRC_ARCEP, SRC_AIDE_FIBRE])}
"""

MAIN_NORMES = f"""
{crumb_html(GUIDES[2])}
<section class="section"><div class="wrap prose">
<p class="eyebrow">UNGÉLEC · Conseil pratique</p>
<h1>{GUIDES[2]['h1']}</h1>
<p class="lead">Le diagnostic électricité est obligatoire à la vente et à la location d’un logement dont l’installation a plus de 15 ans. Ce diagnostic évalue des risques&nbsp;; il ne certifie pas la conformité de l’installation à la norme NF C 15-100.</p>
{bloc_auteur()}
<h2>Quand le diagnostic électricité est obligatoire</h2>
<p>La fiche Service-Public F18692, vérifiée le 17 septembre 2026, prévoit que le propriétaire qui met en location ou en vente un appartement ou une maison individuelle dont l’installation électrique a plus de 15 ans doit fournir un diagnostic électricité au futur locataire ou acquéreur. Le diagnostic est réalisé par un diagnostiqueur certifié, dans les parties privatives du logement et ses dépendances, en aval de l’appareil général de commande et de protection.</p>
<ul class="list">
<li><strong>Location&nbsp;:</strong> le diagnostic doit avoir été réalisé depuis moins de 6 ans à la date de signature du bail. Une attestation de conformité Consuel de moins de 6 ans peut le remplacer.</li>
<li><strong>Vente&nbsp;:</strong> le diagnostic doit avoir été réalisé depuis moins de 3 ans à la date de la promesse de vente ou de l’acte authentique.</li>
<li>Dans les deux cas, il est intégré au dossier de diagnostic technique (DDT) remis à la signature.</li>
</ul>
<h2>Ce que le diagnostiqueur contrôle</h2>
<p>Le diagnostic relève notamment&nbsp;:</p>
<ul class="list">
<li>l’existence et l’accessibilité d’un appareil général de commande et de protection&nbsp;;</li>
<li>un dispositif différentiel de sensibilité appropriée aux conditions de mise à la terre, à l’origine de l’installation&nbsp;;</li>
<li>une protection contre les surintensités adaptée à la section des conducteurs, sur chaque circuit&nbsp;;</li>
<li>une liaison équipotentielle et une installation adaptées dans les locaux contenant une baignoire ou une douche&nbsp;;</li>
<li>les matériels inadaptés à l’usage, les risques de contacts directs et les conducteurs non protégés mécaniquement.</li>
</ul>
<h2>Diagnostic défavorable&nbsp;: par quoi commencer</h2>
<p>Un rapport de diagnostic décrit des anomalies&nbsp;: il ne signifie pas que toute l’installation est à refaire. Deux règles pratiques permettent de prioriser&nbsp;:</p>
<ol class="list">
<li>traiter d’abord ce qui touche directement à la sécurité des personnes&nbsp;: absence de liaison à la terre ou de dispositif différentiel, matériel présentant un risque de contact direct, installation de salle d’eau non adaptée&nbsp;;</li>
<li>demander un devis qui distingue la mise en sécurité de la rénovation complète, avec un chiffrage par anomalie.</li>
</ol>
<p>En location, le bailleur doit délivrer un logement décent et sans danger pour l’occupant&nbsp;: un diagnostic signalant un risque grave justifie une intervention rapide.</p>
<h2>Et si vous faites des travaux&nbsp;?</h2>
<p>Les travaux que vous décidez d’engager ne relèvent pas d’une obligation générale de mise à la norme de tout l’existant. En revanche, les parties créées ou rénovées sont réalisées selon les règles de l’art et la norme NF C 15-100 en vigueur au moment du chantier. Demandez au professionnel de préciser la référence applicable et, si une attestation de conformité est requise, de l’indiquer au devis.</p>
<h2>Ce que UNGÉLEC peut chiffrer</h2>
<p>Après lecture du diagnostic, la <a href="tableau-electrique.html">mise en sécurité et le tableau électrique</a>, la <a href="renovation-electrique.html">rénovation électrique</a> ou un <a href="depannage-electrique.html">dépannage</a> font l’objet d’un devis gratuit et détaillé. Les montants de référence sont publiés sur <a href="tarifs.html">Tarifs et déplacements</a>.</p>
</div></section>
{bloc_cta('Diagnostic défavorable ou vente en préparation&nbsp;?')}
{bloc_voir_aussi([
    ('tableau-electrique.html', 'Tableau électrique : mise en sécurité et remplacement'),
    ('renovation-electrique.html', 'Rénovation électrique'),
    ('conseil-budget-borne-recharge.html', 'Budget d’une borne de recharge à domicile'),
    ('conseils.html', 'Tous les conseils pratiques'),
])}
{bloc_sources([SRC_F18692, SRC_F2533])}
"""

MAIN_BORNE = f"""
{crumb_html(GUIDES[3])}
<section class="section"><div class="wrap prose">
<p class="eyebrow">UNGÉLEC · Conseil pratique</p>
<h1>{GUIDES[3]['h1']}</h1>
<p class="lead">Le budget d’une recharge à domicile comprend le point de charge, le circuit dédié et parfois une reprise du tableau. Depuis le 1er janvier 2026, le crédit d’impôt pour l’installation d’une borne ne s’applique plus aux dépenses payées&nbsp;; en immeuble collectif, la prime Advenir reste active.</p>
{bloc_auteur()}
<h2>Les postes qui composent le budget</h2>
<ul class="list">
<li><strong>Le point de charge&nbsp;:</strong> prise renforcée 16&nbsp;A ou borne de recharge, selon le véhicule, l’emplacement et l’usage.</li>
<li><strong>Le circuit dédié&nbsp;:</strong> câble, disjoncteur et protection différentielle adaptée au véhicule, depuis le tableau jusqu’au point de charge. La longueur du tracé et donc la section du câble comptent dans le devis.</li>
<li><strong>Le tableau&nbsp;:</strong> protection existante disponible ou à créer, voire reprise du tableau&nbsp;; c’est chiffré séparément s’il doit être repris.</li>
<li><strong>L’abonnement&nbsp;:</strong> à vérifier auprès de votre fournisseur d’électricité. Une borne capable de délester la recharge permet parfois de rester sur la puissance souscrite.</li>
<li><strong>La main-d’œuvre&nbsp;:</strong> pose, passage de gaine, perçage et essais.</li>
</ul>
<h2>Aides&nbsp;: historique et conditions à vérifier en 2027</h2>
<p><strong>Crédit d’impôt borne de recharge.</strong> La fiche Service-Public F35578, vérifiée le 15 avril 2026, indique que le crédit d’impôt est supprimé pour les dépenses payées à partir du 1er janvier 2026. Pour les dépenses payées en 2025, il était égal à 75&nbsp;% du montant, limité à 500&nbsp;€ par système de charge pilotable, dans la limite d’un système par logement pour une personne seule et deux pour un couple soumis à imposition commune. Autrement dit&nbsp;: pour une installation payée depuis le 1er janvier 2026, ne l’inscrivez pas en déduction dans votre budget.</p>
<p><strong>Prime Advenir.</strong> Le programme Advenir cible les immeubles collectifs, les entreprises, les parkings ouverts au public et la voirie&nbsp;; les montants publiés le 21 décembre 2026 sur la page «&nbsp;Immeuble collectif&nbsp;» sont de 50&nbsp;% du coût HT, avec un plafond de 1&nbsp;000&nbsp;€ par point de recharge en solution individuelle et de 1&nbsp;660&nbsp;€ par point en solution partagée, et une prime à partir de 12&nbsp;500&nbsp;€ par copropriété pour une infrastructure collective. Ces primes ne concernent pas la maison individuelle et supposent un dossier monté par le demandeur éligible.</p>
<p><strong>Aides locales.</strong> Certaines communes ou intercommunalités proposent leurs propres aides&nbsp;: vérifiez auprès de la mairie ou de votre intercommunalité avant de signer le devis.</p>
<h2>Les montants de départ publiés par UNGÉLEC</h2>
<p>Sur la page <a href="recharge-electrique.html">Recharge de véhicule électrique à domicile</a>, les montants de départ sont publiés&nbsp;: prise renforcée fournie et posée, protection différentielle dédiée et câble de liaison jusqu’à 5&nbsp;m compris, à partir de 699&nbsp;€, pose seule d’un appareil que vous fournissez à partir de 650&nbsp;€, borne fournie et posée sur devis après visite technique. Un tableau à reprendre ou un tracé long est chiffré sur devis après une visite gratuite. Le déplacement est offert jusqu’à 30&nbsp;km par la route et les prix sont nets, TVA non applicable (article L. 233-3 du CIBS).</p>
<h2>Trois questions avant de choisir</h2>
<ul class="list">
<li><strong>Quelle puissance votre véhicule accepte-t-il&nbsp;?</strong> En monophasé, 3,7&nbsp;kW couvre la plupart des trajets quotidiens&nbsp;; au-delà de 3,7&nbsp;kW, l’installation change de nature et UNGÉLEC n’intervient pas.</li>
<li><strong>Quelles sont les qualifications de l’installateur&nbsp;?</strong> Demandez les références de qualification ou habilitation pour la recharge de véhicules électriques et son assurance.</li>
<li><strong>Le devis détaille-t-il tout&nbsp;?</strong> Matériel, protections, longueur de câble, main-d’œuvre, déplacement&nbsp;: c’est ce que prévoit la réglementation sur le devis pour ce type de prestation (fiche F2533).</li>
</ul>
</div></section>
{bloc_cta('Un projet de borne à chiffrer&nbsp;?')}
{bloc_voir_aussi([
    ('recharge-electrique.html', 'Recharge de véhicule électrique à domicile : prix et conditions'),
    ('tableau-electrique.html', 'Tableau électrique : mise en sécurité et remplacement'),
    ('conseil-mise-aux-normes-electrique.html', 'Mise aux normes électrique : obligatoire ou non ?'),
    ('conseils.html', 'Tous les conseils pratiques'),
])}
{bloc_sources([SRC_F35578, SRC_ADVENIR, SRC_F2533])}
"""


def page_guide(guide: dict, main: str, desc: str, sources: list) -> str:
    url = BASE + guide["fichier"]
    jsonld = {
        "@context": "https://schema.org",
        "@graph": [
            business(),
            {
                "@type": "WebPage",
                "@id": url,
                "name": guide["titre"],
                "description": desc,
                "inLanguage": "fr-FR",
                "isPartOf": {"@id": f"{BASE}#website"},
                "about": {"@id": BUSINESS_ID},
                "author": {"@id": BUSINESS_ID},
                "publisher": {"@id": BUSINESS_ID},
                "datePublished": DATE_ISO,
                "dateModified": DATE_ISO,
            },
            breadcrumb_ld([
                ("Accueil", BASE),
                ("Conseils", f"{BASE}conseils.html"),
                (guide["nav"], url),
            ]),
        ],
    }
    html = shell(
        title=f"{guide['titre']} | UNGÉLEC",
        description=desc,
        canonical=url,
        main=f'<div class="wrap return-nav"><a class="return-home" href="/#accueil">'
             '← Retour à l’accueil</a><a href="conseils.html">Tous les conseils</a></div>\n'
             + main.strip(),
        jsonld=json.dumps(jsonld, ensure_ascii=False, indent=1),
    )
    return html.replace(HEADER_SECONDAIRE, header_pour(guide["fichier"]))


DESCS = {
    "conseil-prix-electricien-ain.html": "Déplacement, main-d'œuvre, fournitures, validité : ce qu'un devis d'électricien dans l'Ain doit indiquer et les questions à poser avant de signer.",
    "conseil-fourreau-bouche-fibre.html": "Fourreau bouché après un échec de raccordement fibre : attestation d'échec, responsabilité des infrastructures privées, aide de l'État jusqu'au 31 janvier 2027.",
    "conseil-mise-aux-normes-electrique.html": "Mise aux normes électrique d'un logement ancien : diagnostic électricité obligatoire à la vente et à la location après 15 ans, validité et points contrôlés.",
    "conseil-budget-borne-recharge.html": "Budget d'une borne de recharge à domicile : postes de dépense, crédit d'impôt supprimé pour les dépenses 2026, prime Advenir en immeuble collectif.",
}

MAINS = {
    "conseil-prix-electricien-ain.html": (MAIN_PRIX, [SRC_F2533, SRC_ARRETE_2017]),
    "conseil-fourreau-bouche-fibre.html": (MAIN_FOURREAU, [SRC_ARCEP, SRC_AIDE_FIBRE]),
    "conseil-mise-aux-normes-electrique.html": (MAIN_NORMES, [SRC_F18692, SRC_F2533]),
    "conseil-budget-borne-recharge.html": (MAIN_BORNE, [SRC_F35578, SRC_ADVENIR, SRC_F2533]),
}


def build_hub() -> str:
    cartes = "\n".join(
        f'<a class="card" href="{g["fichier"]}"><span class="rule"></span>'
        f'<h3>{g["nav"]}</h3><p>{g["resume"]}</p>'
        f'<span class="card__more">Lire le guide →</span></a>'
        for g in GUIDES
    )
    main = f"""{crumb_html(None)}
<section class="section"><div class="wrap">
<header class="section__head">
<p class="eyebrow">UNGÉLEC · Conseils pratiques</p>
<h1>Conseils pratiques d’un électricien en Bresse</h1>
<p class="lead">Quatre guides rédigés par Bunly Ung, électricien à Malafretaz, avec des sources officielles datées&nbsp;: devis, fibre, mise aux normes et borne de recharge.</p>
</header>
<div class="actions"><a class="btn" href="/#contact">Demander un devis gratuit</a><a class="btn outline" href="tarifs.html">Voir les tarifs</a></div>
</div></section>
<section class="section tint"><div class="wrap">
<div class="section-title"><h2>Les guides</h2></div>
<div class="grid cards">
{cartes}
</div>
</div></section>
<section class="section"><div class="wrap prose">
<h2>Comment ces conseils sont écrits</h2>
<p>Chaque guide part d’une question courante et cite ses sources officielles en fin de page&nbsp;: Service-Public.fr, Légifrance, Arcep, economie.gouv.fr ou le programme Advenir, avec la date de vérification publiée par la source. Les montants cités sont ceux publiés sur <a href="tarifs.html">Tarifs et déplacements</a> et sur la page <a href="recharge-electrique.html">Recharge de véhicule électrique</a>&nbsp;; aucun prix de marché n’est avancé sans source.</p>
<p>Ces guides sont informatifs&nbsp;: ils ne remplacent pas un diagnostic sur place, qui seul tient compte de l’état réel de votre installation. Un guide n’est modifié que lorsqu’un texte, un montant ou un dispositif change.</p>
{bloc_auteur()}
<h2>Sources utilisées dans la rubrique</h2>
{sources_html(SOURCES_HUB)}
</div></section>
{bloc_cta('Une question qui n’est pas traitée ici&nbsp;?')}
"""
    url = f"{BASE}conseils.html"
    jsonld = {
        "@context": "https://schema.org",
        "@graph": [
            business(),
            {
                "@type": "CollectionPage",
                "@id": url,
                "name": "Conseils pratiques d’un électricien en Bresse",
                "description": "Guides pratiques sourcés : prix d'un électricien, fourreau bouché et fibre, mise aux normes électrique, budget d'une borne de recharge.",
                "inLanguage": "fr-FR",
                "isPartOf": {"@id": f"{BASE}#website"},
                "publisher": {"@id": BUSINESS_ID},
                "datePublished": DATE_ISO,
                "dateModified": DATE_ISO,
                "mainEntity": {
                    "@type": "ItemList",
                    "itemListElement": [
                        {
                            "@type": "ListItem",
                            "position": i,
                            "url": BASE + g["fichier"],
                            "name": g["titre"],
                        }
                        for i, g in enumerate(GUIDES, 1)
                    ],
                },
            },
            breadcrumb_ld([("Accueil", BASE), ("Conseils", url)]),
        ],
    }
    html = shell(
        title="Conseils pratiques d'un électricien dans l'Ain | UNGÉLEC",
        description="Guides pratiques sourcés : prix d'un électricien, fourreau bouché et fibre, mise aux normes électrique, budget d'une borne de recharge à domicile.",
        canonical=url,
        main='<div class="wrap return-nav"><a class="return-home" href="/#accueil">'
             '← Retour à l’accueil</a><a href="services.html">Toutes les prestations</a></div>\n'
             + main.strip(),
        jsonld=json.dumps(jsonld, ensure_ascii=False, indent=1),
    )
    return html.replace(HEADER_SECONDAIRE, header_pour("conseils.html"))


def main() -> None:
    for guide in GUIDES:
        corps, _sources = MAINS[guide["fichier"]]
        html = page_guide(guide, corps, DESCS[guide["fichier"]], _sources)
        (RACINE / guide["fichier"]).write_text(html, encoding="utf-8", newline="\r\n")
        print(f"{guide['fichier']} : {len(html)} caractères")
    hub = build_hub()
    (RACINE / "conseils.html").write_text(hub, encoding="utf-8", newline="\r\n")
    print(f"conseils.html : {len(hub)} caractères")


if __name__ == "__main__":
    main()
