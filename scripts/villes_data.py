"""Contenu des pages « électricien à <ville> ».

Chaque entrée décrit une commune desservie depuis Malafretaz : distance routière
mesurée, itinéraire, communes voisines et contenu local. Les faits tarifaires
proviennent de la v50 de index.html et ne doivent pas être dupliqués ailleurs.
"""

# Barème v50 : 0 € jusqu'à 30 km par la route, 25 € au-delà de 30 et jusqu’à 40 km,
# 45 € au-delà de 40 et jusqu’à 50 km, sur devis au-delà de 50 km.
PALIER_OFFERT = 30
PALIER_25 = 40
PALIER_45 = 50


def palier(distance: float) -> str:
    if distance <= PALIER_OFFERT:
        return "offert"
    if distance <= PALIER_25:
        return "25"
    if distance <= PALIER_45:
        return "45"
    return "devis"


VILLES = [
    {
        "fichier": "electricien-montrevel.html",
        "ville": "Montrevel-en-Bresse",
        "cp": "01340",
        "distance": 2.7,
        "route": "par la D975",
        "voisines": "Jayat, Marsonnas, Malafretaz, Saint-Julien-sur-Reyssouze",
        "intro": "Montrevel-en-Bresse est la commune voisine de mon atelier : à moins de 3 km par la D975, je peux y passer rapidement, y compris pour une petite intervention ou un dépannage.",
        "local": [
            "Le bourg de Montrevel mêle maisons anciennes autour de l’église, pavillons des années 1970-90 et lotissements récents. Les demandes que je reçois le plus souvent concernent des tableaux à remplacer, des prises à ajouter dans une cuisine rénovée et des points lumineux à reprendre après des travaux.",
            "Sur les maisons anciennes du centre, l’encastrement est rarement possible sans dégâts : je privilégie alors des goulottes discrètes et un repérage propre des circuits, plutôt que des saignées dans les murs.",
        ],
        "faq_extra": [],
    },
    {
        "fichier": "electricien-jayat.html",
        "ville": "Jayat",
        "cp": "01340",
        "distance": 5.7,
        "route": "par la D975",
        "voisines": "Montrevel-en-Bresse, Marsonnas, Saint-Julien-sur-Reyssouze, Foissiat",
        "intro": "Jayat se trouve à moins de 6 km de Malafretaz, par la D975. Le déplacement est offert : c’est l’une des communes où j’intervins le plus facilement, souvent dans la même journée.",
        "local": [
            "Le bâti de Jayat est majoritairement pavillonnaire, avec quelques fermes rénovées en périphérie. Beaucoup de maisons des années 1980 ont un tableau d’origine : les différentiels 30 mA manquent parfois, et les circuits cuisine ne sont pas toujours séparés.",
            "Dans les fermes rénovées, l’installation électrique a souvent été reprise par étapes. Je fais un état des lieux complet avant de proposer quoi que ce soit, pour distinguer ce qui est dangereux de ce qui peut attendre.",
        ],
        "faq_extra": [],
    },
    {
        "fichier": "electricien-marsonnas.html",
        "ville": "Marsonnas",
        "cp": "01340",
        "distance": 7.7,
        "route": "par la D26",
        "voisines": "Montrevel-en-Bresse, Jayat, Béréziat, Saint-Sulpice",
        "intro": "Marsonnas est à moins de 8 km de l’atelier, par la D26. Déplacement offert, y compris pour les petites demandes : une prise à changer, un luminaire à poser, un disjoncteur qui déclenche.",
        "local": [
            "La commune est rurale : maisons de village, fermes rénovées et pavillons récents. Les installations y sont très hétérogènes, avec parfois des extensions successives mal repérées au tableau.",
            "Mon approche reste la même qu’à Malafretaz : un devis écrit qui distingue la mise en sécurité immédiate, les travaux indispensables et les améliorations possibles.",
        ],
        "faq_extra": [],
    },
    {
        "fichier": "electricien-attignat.html",
        "ville": "Attignat",
        "cp": "01340",
        "distance": 4.6,
        "route": "par la D975",
        "voisines": "Montrevel-en-Bresse, Viriat, Polliat, Saint-Martin-le-Châtel",
        "intro": "Attignat est à moins de 5 km de Malafretaz, par la D975. Déplacement offert : je peux y intervenir vite, y compris en fin de journée pour un dépannage.",
        "local": [
            "Attignat s’est beaucoup développé : le centre ancien côtoie des lotissements récents. Dans le neuf, les demandes portent surtout sur des ajouts — prises USB, éclairage extérieur, borne de recharge — et dans l’ancien sur des remises en conformité.",
            "Pour les pavillons récents, je vérifie systématiquement la place disponible dans le tableau avant de proposer un circuit supplémentaire : c’est ce qui évite les mauvaises surprises au moment du raccordement.",
        ],
        "faq_extra": [],
    },
    {
        "fichier": "electricien-polliat.html",
        "ville": "Polliat",
        "cp": "01310",
        "distance": 11.8,
        "route": "par la D1079",
        "voisines": "Viriat, Attignat, Saint-Denis-lès-Bourg, Buellas",
        "intro": "Polliat est à une douzaine de kilomètres de l’atelier, par la D1079. Le déplacement reste offert, comme pour toutes les communes situées à moins de 30 km par la route.",
        "local": [
            "Polliat combine un bourg ancien, des hameaux et des lotissements le long de la D1079. Les maisons y sont souvent équipées d’un tableau des années 1990, correct mais parfois saturé quand la cuisine et la buanderie ont été refaites.",
            "J’y interviens régulièrement pour des ajouts de circuits spécialisés, des remplacements de prises abîmées et des mises en sécurité de tableau avant une vente ou une location.",
        ],
        "faq_extra": [],
    },
    {
        "fichier": "electricien-viriat.html",
        "ville": "Viriat",
        "cp": "01440",
        "distance": 11.8,
        "route": "par la D1079",
        "voisines": "Bourg-en-Bresse, Polliat, Attignat, Saint-Denis-lès-Bourg",
        "intro": "Viriat est à une douzaine de kilomètres de Malafretaz, par la D1079. Déplacement offert : la commune est dans ma zone habituelle, sans supplément.",
        "local": [
            "Viriat est une commune étendue, entre bourg, zones d’activité et quartiers pavillonnaires. Les chantiers y sont variés : rénovation complète de maison ancienne, mise en conformité d’un appartement, ou simple ajout de prises dans un pavillon.",
            "Pour les locaux professionnels de la zone d’activité, j’intervins sur l’éclairage, les prises de bureau et les tableaux secondaires, en planifiant les travaux pour ne pas bloquer l’activité.",
        ],
        "faq_extra": [],
    },
    {
        "fichier": "electricien-bourg-en-bresse.html",
        "ville": "Bourg-en-Bresse",
        "cp": "01000",
        "distance": 16.0,
        "route": "par la D1079",
        "voisines": "Viriat, Saint-Denis-lès-Bourg, Ceyzériat, Péronnas",
        "intro": "Bourg-en-Bresse est à 16 km de l’atelier, par la D1079. Le déplacement est offert : la préfecture de l’Ain fait pleinement partie de ma zone d’intervention.",
        "local": [
            "À Bourg-en-Bresse, le bâti est très divers : immeubles anciens du centre, maisons de ville, pavillons des années 1960-80 et résidences récentes en périphérie. Chaque configuration impose ses contraintes, notamment dans les appartements où les gaines sont étroites et les parties communes à respecter.",
            "J’intervins aussi bien pour un tableau à remplacer que pour une recherche de panne, un ajout de prises ou l’installation d’une borne de recharge sur une place de parking privative.",
        ],
        "faq_extra": [],
    },
    {
        "fichier": "electricien-saint-denis-les-bourg.html",
        "ville": "Saint-Denis-lès-Bourg",
        "cp": "01000",
        "distance": 15.9,
        "route": "par la D1079",
        "voisines": "Bourg-en-Bresse, Viriat, Polliat, Buellas",
        "intro": "Saint-Denis-lès-Bourg est à 16 km de Malafretaz, par la D1079. Déplacement offert : la commune est desservie sans supplément, comme Bourg-en-Bresse.",
        "local": [
            "Saint-Denis-lès-Bourg est une commune résidentielle, avec un centre ancien, des lotissements et quelques entreprises le long de la D1079. Les demandes portent souvent sur des maisons des années 1970-90 dont l’installation n’a pas suivi les rénovations successives.",
            "Je vérifie en priorité la terre, les différentiels et la séparation des circuits sensibles (cuisine, salle d’eau, chauffage) avant de proposer des ajouts.",
        ],
        "faq_extra": [],
    },
    {
        "fichier": "electricien-ceyzeriat.html",
        "ville": "Ceyzériat",
        "cp": "01250",
        "distance": 24.8,
        "route": "par la D979",
        "voisines": "Bourg-en-Bresse, Jasseron, Montagnat, Revonnas",
        "intro": "Ceyzériat est à 25 km de l’atelier, par la D979. Le déplacement reste offert : la limite des 30 km par la route couvre toute la commune.",
        "local": [
            "Ceyzériat est un bourg de caractère au pied du Revermont, avec des maisons anciennes en pierre, des villas et des pavillons plus récents. Dans l’ancien, les murs épais et les gaines étroites imposent souvent des passages apparents soignés.",
            "J’y interviens pour des rénovations partielles, des mises en conformité avant location et des dépannages, en tenant compte des contraintes propres au bâti ancien.",
        ],
        "faq_extra": [],
    },
    {
        "fichier": "electricien-macon.html",
        "ville": "Mâcon",
        "cp": "71000",
        "distance": 27.3,
        "route": "par la D975 et la D906",
        "voisines": "Vonnas, Pont-de-Vaux, Crêches-sur-Saône, Chaintré",
        "intro": "Mâcon se situe près de la limite des 30 km : vérifiez votre adresse sur la carte des déplacements. Le déplacement est offert si l’adresse se situe à 30 km ou moins par la route ; au-delà, le barème s’applique (25 € jusqu’à 40 km). Le montant est confirmé selon l’adresse réelle.",
        "local": [
            "Le bâti mâconnais est varié : immeubles anciens du centre, autour des rues piétonnes et de Saint-Vincent, pavillons sur les hauteurs et lotissements récents en périphérie. Chaque configuration a ses contraintes propres.",
            "Dans les immeubles du centre, l’installation date souvent des années 1960-80 : je reprends les circuits un par un, avec des goulottes discrètes quand l’encastrement abîmerait les finitions. En périphérie, les demandes portent plutôt sur des ajouts : circuits pour une cuisine ouverte, prises extérieures, éclairage de terrasse.",
        ],
        "exemples": [
            ("Appartement ancien du centre", "Rez-de-chaussée d’avant-guerre avec deux circuits et aucun différentiel : petit tableau neuf dans un placard technique, alimentation des pièces humides en goulottes peintes, différentiel 30 mA et liaisons équipotentielles dans la salle d’eau. Chantier mené en trois demi-journées pour laisser les occupants sur place le soir."),
            ("Pavillon des années 1990 avant achat", "Tableau correct mais circuits d’éclairage surchargés, aucune prise au garage, VMC non raccordée : reprise des connexions, ligne dédiée pour la VMC, ajout de quatre prises au garage sous goulotte, repérage complet du tableau. Chaque poste est chiffré ligne par ligne dans le devis."),
            ("Cuisine ouverte et TV murale", "Deux réglettes LED sur circuit dédié au-dessus du plan de travail, interrupteur près de la porte, prises ajoutées. Dans le même passage : fixation du téléviseur sur mur porteur et passage des câbles dans un cache blanc."),
        ],
        "faq_extra": [
            ("Intervenez-vous dans les appartements en copropriété ?", "Oui, pour la partie privative du logement. Si des parties communes doivent être ouvertes, j’intervins après accord du syndic et je vous indique ce qui relève de la copropriété."),
            ("Comment se passe un déplacement à Mâcon ?", "Je regroupe si possible plusieurs interventions du secteur sur la même journée. Le déplacement est offert jusqu’à 30 km par l’itinéraire routier le plus court sans autoroute, en aller simple depuis le centre de Malafretaz ; le centre de Mâcon est à environ 30 km, donc selon l’adresse exacte il peut être offert ou facturé 25 € (plus de 30 à 40 km). Le montant est confirmé avant accord."),
        ],
    },
]

# Titres de la section locale : le premier paragraphe de « local » décrit le
# bâti, il ne peut pas servir de titre.
TITRES_LOCAUX = {
    'electricien-montrevel.html': 'Un bourg ancien et des lotissements récents',
    'electricien-jayat.html': 'Un bâti pavillonnaire des années 1980',
    'electricien-marsonnas.html': 'Un habitat rural aux installations hétérogènes',
    'electricien-attignat.html': 'Entre centre ancien et lotissements récents',
    'electricien-polliat.html': 'Un bourg étendu le long de la D1079',
    'electricien-viriat.html': 'Du bourg aux zones d’activité',
    'electricien-bourg-en-bresse.html': 'Un bâti très divers, du centre aux quartiers récents',
    'electricien-saint-denis-les-bourg.html': 'Une commune résidentielle au nord de Bourg',
    'electricien-ceyzeriat.html': 'Un bourg de caractère au pied du Revermont',
    'electricien-macon.html': 'Le bâti mâconnais, du centre ancien aux hauteurs',
}

for _ville in VILLES:
    _ville['titre_local'] = TITRES_LOCAUX[_ville['fichier']]
