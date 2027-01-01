"""Référentiel commercial UNGÉLEC. Les montants sont nets, en euros.
Modifier ici puis exécuter python scripts/sync_commercial.py.
Les autres libellés historiques sont contrôlés par les tests de cohérence.
"""
TARIFS = {
    "electricite_h": 70, "bricolage_h": 50, "minimum_domicile": 95,
    "panne": 135, "panne_heures": 2, "pose_premier_point": 95,
    "pose_point_suivant": 55, "fourni_pose": 110,
    "prise_renforcee": 699, "pose_borne": 650, "cable_inclus_m": 5,
    "cable_borne_m": 12, "distance_gratuite": 30,
    "distance_intermediaire": 40, "distance_max": 50,
    "deplacement_1": 25, "deplacement_2": 45,
}
TVA = "article L. 233-3 du CIBS"
CIRCUIT_BORNE = ("Circuit de borne préparé pour une évolution à 32 A, avec protection 40 A "
    "et différentiel dédié si la notice et l’installation le permettent ; borne verrouillée à 16 A (3,7 kW).")
