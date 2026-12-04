"""Contenu des pages « électricien à <ville> ».

Chaque entrée décrit une commune desservie depuis Malafretaz : distance routière
mesurée, itinéraire, communes voisines et contenu local. Les faits tarifaires
proviennent de la v50 de index.html et ne doivent pas être dupliqués ailleurs.
"""

# Barème v50 : 0 € jusqu'à 30 km par la route, 25 € de 30 à 40 km,
# 45 € de 40 à 50 km, sur devis au-delà de 50 km.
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
        "intro": "Saint-Denis-lès-Bourg est à 16 km de Malafretaz, par la D1079. Déplacement offert : la commune est desservie sans supplément, comme Bourg-en-Bresse et Mâcon.",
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
        "intro": "Mâcon est à 27 km de Malafretaz, par la D975 et la D906. Le déplacement est offert : Mâcon fait partie des communes explicitement couvertes par la zone des 30 km.",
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
            ("Comment se passe un déplacement à Mâcon ?", "Je regroupe si possible plusieurs interventions du secteur sur la même journée. Le déplacement reste offert jusqu’à 30 km par la route, donc pour Mâcon il n’y a pas de supplément."),
        ],
    },
    {
        "fichier": "electricien-amberieu.html",
        "ville": "Ambérieu-en-Bugey",
        "cp": "01500",
        "distance": 56.3,
        "route": "par la D1075",
        "voisines": "Ambronay, Saint-Denis-en-Bugey, Château-Gaillard, Leyment",
        "intro": "Ambérieu-en-Bugey se situe à 56 km de Malafretaz, par la D1075. Au-delà de 50 km par la route, le déplacement est chiffré sur devis, selon le chantier et les interventions regroupées dans le secteur.",
        "local": [
            "Ambérieu se trouve sur l’axe qui relie Bourg-en-Bresse à Lyon : la ville mêle quartiers pavillonnaires, ensembles plus anciens autour du centre et activité industrielle dans sa zone. Cette diversité se retrouve dans les chantiers : maisons des années 1970-80 à remettre aux normes, pavillons récents où l’on ajoute prises et éclairage LED, locatifs à sécuriser entre deux locataires.",
            "La proximité du Bugey et de ses reliefs concerne aussi les communes du plateau, que je peux desservir au passage lorsqu’un chantier est planifié dans le secteur.",
        ],
        "exemples": [
            ("Maison individuelle des années 1980", "Remplacement du tableau vétuste par un coffret neuf avec différentiels 30 mA, ajout de prises dans la cuisine et les chambres, liaison équipotentielle de la salle de bains, repérage complet des circuits."),
            ("Appartement entre deux locations", "Contrôle de l’installation existante, remplacement des prises et interrupteurs abîmés, circuit dédié pour le lave-linge, protection renforcée de la partie nuit, attestation des points de contrôle avant remise en location."),
            ("Pavillon récent côté Bugey", "Remplacement des spots halogènes par des LED dimmables, points lumineux extérieurs avec détecteur, prises USB dans les chambres, lignes dédiées pour plaque à induction et four."),
        ],
        "faq_extra": [
            ("Le déplacement à Ambérieu est-il compris dans le tarif ?", "Non : au-delà de 50 km par la route, le déplacement est sur devis. Je l’indique séparément et je regroupe si possible plusieurs chantiers du secteur pour le contenir."),
            ("Pouvez-vous intervenir dans la zone industrielle ?", "Oui pour les petits locaux tertiaires : bureaux, ateliers, commerces. Pour les installations industrielles complexes, je préfère le dire franchement et vous orienter vers un confrère spécialisé."),
        ],
    },
    {
        "fichier": "electricien-oyonnax.html",
        "ville": "Oyonnax",
        "cp": "01100",
        "distance": 78.6,
        "route": "par la D1084",
        "voisines": "Bellignat, Arbent, Échallon, Saint-Martin-du-Frêne",
        "intro": "Oyonnax est à 78 km de Malafretaz, par la D1084. Au-delà de 50 km par la route, le déplacement est sur devis ; je planifie les interventions du Haut-Bugey en regroupant les chantiers.",
        "local": [
            "Oyonnax cumule des situations très différentes : la zone industrielle de plasturgie et ses locaux d’activité, des immeubles et quartiers des années 1960-70 souvent à réhabiliter, et des pavillons récents sur les coteaux. Chacun a ses besoins propres.",
            "Dans les logements anciens, le tableau d’origine ne suit plus : je propose une remise à niveau progressive, en commençant par les protections différentielles et la mise à la terre.",
        ],
        "exemples": [
            ("Réhabilitation d’un T3 des années 1970", "Remplacement du tableau d’origine, ajout de différentiels, reprise des prises du séjour et de la cuisine, repérage complet des circuits."),
            ("Petit local professionnel en zone d’activité", "Éclairage LED d’un bureau et d’un atelier de réception, prises sur goulotte, ligne dédiée pour un équipement de bureau, travail planifié pour ne pas bloquer l’activité."),
            ("Pavillon récent sur les hauteurs", "Extension de circuits pour une pièce aménagée en bureau, éclairage LED avec détecteur pour l’entrée et le garage, prises USB dans la cuisine."),
        ],
        "faq_extra": [
            ("Intervenez-vous vraiment à Oyonnax ?", "Oui, à 78 km par la D1084. Le déplacement est sur devis et je regroupe si possible les chantiers du Haut-Bugey sur la même journée."),
            ("Travaillez-vous dans les appartements anciens ?", "Oui. Une grande partie du bâti oyonnaxien date des années 1950-70 et mérite une remise à niveau : tableau, différentiels, prises, éclairage. Diagnostic puis devis écrit avant tout chantier."),
        ],
    },
    {
        "fichier": "electricien-villefranche.html",
        "ville": "Villefranche-sur-Saône",
        "cp": "69400",
        "distance": 78.4,
        "route": "par la D1075",
        "voisines": "Gleizé, Arnas, Limas, Anse, Denicé",
        "intro": "Villefranche-sur-Saône est à 78 km de Malafretaz, par la D1075. Au-delà de 50 km par la route, le déplacement est sur devis ; les interventions dans le Caladois sont planifiées à la journée.",
        "local": [
            "Villefranche concentre trois réalités de chantier bien distinctes : l’habitat ancien du centre caladois, les résidences récentes et lotissements des communes voisines, et les commerces de centre-ville.",
            "Dans l’ancien, les installations vétustes et les gaines étroites imposent souvent des mises aux normes progressives, avec goulottes discrètes quand l’encastrement n’est pas possible. Dans le récent, les demandes portent sur des ajouts : circuits dédiés, prises USB, éclairage LED piloté, recharge de véhicule.",
        ],
        "exemples": [
            ("Mise en conformité d’un appartement ancien", "Reprise du tableau, différentiels 30 mA, liaisons équipotentielles de la salle d’eau, remplacement des prises et interrupteurs abîmés, repérage des circuits."),
            ("Tableau et circuit dédié pour une borne, pavillon récent", "Ajout d’une ligne dédiée depuis le tableau, extension avec différentiel dédié, passage encastré par le sous-sol, pose et raccordement de la borne, essai de charge et repérage."),
            ("Éclairage et prises de vitrine", "Remplacement d’un rail halogène par des rails LED dimmables, ajout de prises derrière les caisses, sécurisation d’un tableau surchargé, travaux réalisés en soirée pour ne pas fermer la boutique."),
        ],
        "faq_extra": [
            ("Le déplacement à Villefranche est-il facturé ?", "Au-delà de 50 km par la route, il est sur devis. Je l’indique séparément et je privilégie les interventions groupées sur la même journée pour le contenir."),
            ("Travaillez-vous pour les commerces ?", "Oui, sur devis : éclairage de vitrine, prises, tableau, dépannage. Je planifie les travaux en soirée ou tôt le matin pour limiter l’impact sur l’activité."),
        ],
    },
    {
        "fichier": "electricien-lons-le-saunier.html",
        "ville": "Lons-le-Saunier",
        "cp": "39000",
        "distance": 79.4,
        "route": "par la D3 puis la N83",
        "voisines": "Montmorot, Perrigny, Lavigny, Saint-Didier",
        "intro": "Lons-le-Saunier est à 79 km de Malafretaz, par la D3 puis la N83. Au-delà de 50 km par la route, le déplacement est sur devis ; les chantiers du Jura sont planifiés à la journée.",
        "local": [
            "Lons-le-Saunier et ses environs mêlent habitat rénové, maisons individuelles et résidences aux portes de la Bresse. Beaucoup de logements ont une électricité d’origine : tableau ancien, prise de terre fragile, circuits inégaux.",
            "Chaque intervention commence par l’état réel de l’installation, pas par un catalogue de travaux. Je distingue ce qui est dangereux, ce qui est indispensable et ce qui peut attendre.",
        ],
        "exemples": [
            ("Maison de ville des années 1960", "Remise à plat du tableau, remplacement des circuits les plus sollicités, prises et points lumineux repris en partant de l’existant quand il est sain."),
            ("Mise aux normes avant location", "Différentiels 30 mA, sections de câbles, liaisons équipotentielles, nombre de prises par pièce : mise à niveau progressive ou complète selon le budget."),
            ("Dépannage après orage", "Diagnostic avant réparation : identification du circuit fautif, remplacement du dispositif de protection, contrôle de la prise de terre, explication simple de la cause."),
        ],
        "faq_extra": [
            ("Quel est le coût du déplacement à Lons-le-Saunier ?", "Il est sur devis, car la commune se situe au-delà de 50 km par la route. Le montant est indiqué séparément dans le devis écrit, avant tout engagement."),
            ("Faut-il tout refaire dans une maison ancienne ?", "Pas forcément. Je commence par un état des lieux : ce qui est sain reste, ce qui est dangereux est traité en priorité. Le devis distingue l’urgent et l’optionnel."),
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
    'electricien-amberieu.html': 'Une ville du corridor Bourg–Lyon',
    'electricien-oyonnax.html': 'Plasturgie, quartiers anciens et pavillons récents',
    'electricien-villefranche.html': 'Trois réalités de chantier dans le Caladois',
    'electricien-lons-le-saunier.html': 'Un habitat varié aux portes de la Bresse',
}

for _ville in VILLES:
    _ville['titre_local'] = TITRES_LOCAUX[_ville['fichier']]
