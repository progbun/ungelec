# -*- coding: utf-8 -*-
"""Moteur de devis UNGÉLEC — grille tarifaire validée le 18/12/2026 (issue #100).

Le moteur est la seule source des montants : aucun prix n'est accepté en entrée.
Règles VALIDÉES uniquement :
  - 1er remplacement standard prise/interrupteur sur point existant, pose seule (hors fournitures) ... 95 EUR
  - chaque point standard supplémentaire, même visite et même adresse, pose seule ................... 55 EUR
    (hors création/modification de circuit, réparation imprévue ou accès complexe : sur devis)
  - fourni-posé standard (appareillage Legrand) sur point existant ................................. dès 110 EUR / point,
    AUCUNE dégressivité fourni-posé validée : le prix unitaire ne baisse jamais avec la quantité
  - minimum 95 EUR uniquement en bricolage et informatique à domicile, déplacement inclus ; un seul déplacement par visite
  - déplacement routier aller simple depuis Malafretaz :
      <= 30 km : offert | > 30 et <= 40 km : 25 EUR | > 40 et <= 50 km : 45 EUR | > 50 km : sur devis (non chiffré)
  - électricité 70 EUR / h, bricolage 50 EUR / h, au prorata, sans arrondi à l'heure supérieure
  - recherche de panne : 135 EUR jusqu'à 2 h, puis 17,50 EUR par tranche de 15 minutes entamée (70 EUR/h), après accord
  - devis gratuit
  - prix nets : « TVA non applicable — article L. 233-3 du CIBS » ; ni TTC ni taux de TVA affiché

Tout ce qui n'est pas validé reste sur devis (ligne « à confirmer », total partiel) ou bloque le calcul :
aucun montant n'est inventé ni extrapolé.

Entrée : dict structuré. Sortie : dict devis complet. Même entrée -> même sortie
(aucun aléa, aucun horodatage, calculs en Decimal).
"""
from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP, ROUND_CEILING
from datetime import date
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from commercial import TARIFS as T, TVA

TVA_TAUX = Decimal("0")
MENTION_TVA = f"TVA non applicable — {TVA}"

IDENTITE = {
    "nom": "UNGÉLEC — Bunly Ung, entrepreneur individuel",
    "adresse": "370 route du Costal, 01340 Malafretaz",
    "siret": "SIRET 824 533 103 00027",
    "siren": "SIREN 824 533 103",
}

# Barème des prestations chiffrées (libellé, prix unitaire, unité).
# « pose_seule » : le 1er point est à 95 EUR puis chaque point suivant à 55 EUR (voir POINT_SUPPLEMENTAIRE).
BAREME = {
    "pose_seule": (
        "Remplacement standard d’une prise ou d’un interrupteur sur point existant — pose seule, hors fournitures",
        Decimal(str(T["pose_premier_point"])),
        "point",
    ),
    "fourni_posee_standard": (
        "Fourniture et pose d’un appareillage standard (Legrand) sur point existant",
        Decimal(str(T["fourni_pose"])),
        "point",
    ),
    "electricite": ("Main-d’œuvre électricité au temps passé", Decimal(str(T["electricite_h"])), "heure"),
    "bricolage": ("Main-d’œuvre petit bricolage au temps passé", Decimal(str(T["bricolage_h"])), "heure"),
    "informatique_domicile": ("Assistance informatique à domicile", Decimal(str(T["bricolage_h"])), "heure"),
    "informatique_distance": ("Assistance informatique à distance", Decimal(str(T["bricolage_h"])), "heure"),
    "panne": ("Recherche de panne — forfait jusqu’à 2 h", Decimal(str(T["panne"])), "forfait"),
}

# Borne de recharge et prise renforcée (grille validée le 31/12/2026).
# Prix affichés hors longueur : câble jusqu'à 5 m compris, puis 12 EUR/m en cheminement simple.
RECHARGE = {
    "recharge_prise_renforcee": (
        "Prise renforcée fournie et posée — 16 A, recharge jusqu’à 3,7 kW, protection "
        "différentielle dédiée et câble jusqu’à 5 m",
        Decimal(str(T["prise_renforcee"])),
    ),
    "recharge_pose_seule_borne": (
        "Pose seule — borne réglable fournie par vos soins, livrée réglée et verrouillée "
        "à 16 A (3,7 kW), circuit dimensionné selon la notice et l’installation, protection différentielle dédiée et câble jusqu’à 5 m",
        Decimal(str(T["pose_borne"])),
    ),
    "recharge_borne_fournie": (
        "Borne fournie et posée — borne réglable et verrouillée à 16 A (3,7 kW), "
        "câble jusqu’à 5 m",
        None,
    ),
}
RECHARGE_METRES_INCLUS = Decimal(str(T["cable_inclus_m"]))
RECHARGE_PRIX_METRE = Decimal(str(T["cable_borne_m"]))
CONFORMITE_ISO_15118_20_A_PARTIR_DE = date(2027, 1, 1)

POINT_SUPPLEMENTAIRE = Decimal(str(T["pose_point_suivant"]))
POINT_SUPPLEMENTAIRE_LIBELLE = (
    "Point standard supplémentaire en pose seule — même visite et même adresse"
)
TRANCHE_PANNE_HEURES = Decimal(str(T["panne_tranche_minutes"])) / Decimal("60")
TRANCHE_PANNE_PRIX = Decimal(str(T["electricite_h"])) * TRANCHE_PANNE_HEURES
HEURE_SUPPLEMENTAIRE_LIBELLE = (
    f"Recherche de panne — tranche de {T['panne_tranche_minutes']} minutes entamée au-delà de 2 h (après accord)"
)

MINIMUM_INTERVENTION = Decimal(str(T["minimum_domicile"]))
DUREE_FORFAIT_PANNE = Decimal(str(T["panne_heures"]))

# Déplacement routier aller simple depuis Malafretaz : (plafond km inclus, montant).
DEPLACEMENT = [
    (Decimal(str(T["distance_gratuite"])), Decimal("0")),
    (Decimal(str(T["distance_intermediaire"])), Decimal(str(T["deplacement_1"]))),
    (Decimal(str(T["distance_max"])), Decimal(str(T["deplacement_2"]))),
]

# Prestations explicitement hors grille validée : jamais chiffrées, toujours « sur devis ».
HORS_GRILLE = {
    "creation_circuit": "Création de circuit",
    "modification_circuit": "Modification de circuit",
    "reparation_imprevue": "Réparation imprévue",
    "acces_complexe": "Intervention avec accès complexe",
    "sur_devis": "Prestation sur devis",
}


class BlocageDevis(Exception):
    """Donnée manquante ou invalide : on bloque, on n'invente rien."""

    def __init__(self, code, message, details=None):
        super().__init__(message)
        self.code = code
        self.message = message
        self.details = details or {}


def _d(v):
    if isinstance(v, Decimal):
        return v
    if isinstance(v, bool) or v is None:
        raise BlocageDevis("valeur_invalide", f"Valeur numérique invalide : {v!r}")
    if isinstance(v, (int, float, str)):
        try:
            d = Decimal(str(v).replace(",", "."))
        except Exception:
            raise BlocageDevis("valeur_invalide", f"Valeur numérique illisible : {v!r}")
        if not d.is_finite():
            raise BlocageDevis("valeur_invalide", f"Valeur numérique invalide : {v!r}")
        return d
    raise BlocageDevis("valeur_invalide", f"Valeur numérique invalide : {v!r}")


def _euros(x):
    return _d(x).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def _num(x):
    """Decimal -> float pour JSON (arrondi au centime), sans imprécision de calcul."""
    return float(_euros(x))


def _pluriel(unite, qte):
    if _d(qte) > 1 and unite in ("point", "heure", "forfait"):
        return unite + "s"
    return unite


def deplacement_du_km(distance_km):
    """Retourne (montant Decimal ou None, statut) : 'offert' | 'facture' | 'a_confirmer'."""
    d = _d(distance_km)
    if d < 0:
        raise BlocageDevis("distance_negative", f"Distance négative : {d}")
    for plafond, montant in DEPLACEMENT:
        if d <= plafond:
            return montant, ("offert" if montant == 0 else "facture")
    return None, "a_confirmer"


def libelle_tranche(distance_km):
    d = _d(distance_km)
    if d <= Decimal("30"):
        return "offert jusqu’à 30 km"
    if d <= Decimal("40"):
        return "30-40 km"
    if d <= Decimal("50"):
        return "40-50 km"
    return "au-delà de 50 km"


def _ligne_prix(designation, typ, qte, unite, pu):
    montant = _euros(_d(pu) * _d(qte))
    return {
        "designation": designation,
        "type": typ,
        "quantite": _num(qte),
        "unite": _pluriel(unite, qte),
        "prix_unitaire_net": _num(pu),
        "montant_net": _num(montant),
    }


def _ligne_a_confirmer(designation, typ, message, details=None):
    ligne = {
        "designation": designation,
        "type": typ,
        "quantite": None,
        "unite": None,
        "prix_unitaire_net": None,
        "montant_net": None,
        "a_confirmer": True,
    }
    if details:
        ligne["details"] = details
    return ligne, message


def _quantite_entiere(p, i, typ):
    qte = _d(p.get("quantite"))
    if qte <= 0:
        raise BlocageDevis(
            "quantite_invalide",
            f"Ligne {i} ({typ}) : quantité {qte} invalide (doit être strictement positive).",
            {"ligne": i, "type": typ, "quantite": str(qte)},
        )
    if qte != qte.to_integral_value():
        raise BlocageDevis(
            "quantite_invalide",
            f"Ligne {i} ({typ}) : la quantité doit être un nombre entier de points (reçu {qte}).",
            {"ligne": i, "type": typ, "quantite": str(qte)},
        )
    return qte


def _duree_heures(p, i, typ):
    duree = _d(p.get("duree_h"))
    if duree <= 0:
        raise BlocageDevis(
            "duree_invalide",
            f"Ligne {i} ({typ}) : durée {duree} h invalide (doit être strictement positive).",
            {"ligne": i, "type": typ, "duree_h": str(duree)},
        )
    return duree


def _verifier_ligne(p, i):
    if not isinstance(p, dict):
        raise BlocageDevis("ligne_invalide", f"Ligne {i} illisible.", {"ligne": i})
    for interdit in ("prix", "montant", "total", "tarif"):
        if p.get(interdit) is not None:
            raise BlocageDevis(
                "champ_prix_interdit",
                f"Ligne {i} : le champ '{interdit}' n'est pas admis, le prix vient du moteur.",
                {"ligne": i, "champ": interdit},
            )
    typ = p.get("type")
    if typ not in BAREME and typ not in HORS_GRILLE and typ not in RECHARGE:
        raise BlocageDevis(
            "prix_inconnu",
            f"Ligne {i} : type de prestation '{typ}' sans prix validé. Blocage, aucun prix inventé.",
            {"ligne": i, "type": typ,
             "types_valides": sorted(BAREME) + sorted(HORS_GRILLE) + sorted(RECHARGE)},
        )
    return typ


def _longueur_metres(p, i):
    """Longueur de câble en mètres entiers : une valeur fractionnaire ou absente bloque."""
    if p.get("longueur_m") is None:
        raise BlocageDevis(
            "longueur_manquante",
            f"Ligne {i} : longueur de câble (longueur_m, mètres entiers) requise pour chiffrer.",
            {"ligne": i},
        )
    d = _d(p["longueur_m"])
    if d < 0 or d != d.to_integral_value():
        raise BlocageDevis(
            "longueur_invalide",
            f"Ligne {i} : longueur_m doit être un nombre entier de mètres (reçu {p['longueur_m']!r}).",
            {"ligne": i, "longueur_m": str(p["longueur_m"])},
        )
    return d


def _verifier_conditions_recharge(p, i, typ):
    """Périmètre borne réglable 16 A / prise renforcée : maison individuelle monophasée."""
    if p.get("maison_individuelle") is not True or p.get("monophase") is not True:
        raise BlocageDevis(
            "hors_perimetre_recharge",
            f"Ligne {i} : maison individuelle en monophasé requise "
            "(triphasé, copropriété, voirie : hors périmètre).",
            {"ligne": i, "type": typ},
        )
    if typ in ("recharge_pose_seule_borne", "recharge_borne_fournie"):
        if p.get("puissance_nominale_kw") is None:
            raise BlocageDevis("puissance_nominale_manquante", "Puissance nominale de la borne à confirmer.")
        puissance = _d(p["puissance_nominale_kw"])
        if puissance not in (Decimal("3.7"), Decimal("7.4")):
            raise BlocageDevis("hors_perimetre_recharge", "Seules les bornes nominales de 3,7 ou 7,4 kW sont étudiées.")
        if p.get("eligibilite_reglementaire_confirmee") is not True:
            raise BlocageDevis("eligibilite_a_confirmer", "Éligibilité réglementaire et puissance totale de l’infrastructure à vérifier avant devis.")
        if puissance == Decimal("7.4") and p.get("bridage_constructeur_documente") is not True:
            raise BlocageDevis("bridage_a_confirmer", "Limitation verrouillée à 3,7 kW à documenter selon la notice constructeur.")
        if p.get("verrouillage_16a") not in ("cle", "outil"):
            raise BlocageDevis(
                "verrouillage_a_confirmer",
                f"Ligne {i} : verrouillage à 16 A de la borne à confirmer (cle ou outil).",
                {"ligne": i, "type": typ},
            )
        if not (p.get("differentiel_type_b") is True or p.get("detection_6ma_dc") is True):
            raise BlocageDevis(
                "protection_dc_a_confirmer",
                f"Ligne {i} : différentiel type B ou détection 6 mA DC requis pour cette borne.",
                {"ligne": i, "type": typ},
            )


def _ligne_recharge(p, i, typ, index, lignes, a_confirmer):
    """Ajoute la ligne de prix (ou la ligne à confirmer) d'une prestation de recharge."""
    _verifier_conditions_recharge(p, i, typ)
    longueur = _longueur_metres(p, i)
    libelle, base = RECHARGE[typ]
    metres_sup = longueur - RECHARGE_METRES_INCLUS if longueur > RECHARGE_METRES_INCLUS else Decimal("0")

    if typ == "recharge_borne_fournie" or (typ == "recharge_prise_renforcee" and metres_sup > 0):
        motif = ("selon le modèle de borne" if typ == "recharge_borne_fournie"
                 else "au-delà de 5 m de câble")
        ligne, msg = _ligne_a_confirmer(
            f"{libelle} — sur devis ({motif})", typ,
            f"Visite {index}, ligne {i} : {motif}, aucun montant validé — devis sur mesure requis.",
            {"ligne": i, "longueur_m": _num(longueur)},
        )
        lignes.append(ligne)
        a_confirmer.append(msg)
        return

    lignes.append(_ligne_prix(libelle, typ, 1, "forfait", base))
    if metres_sup > 0:
        lignes.append(_ligne_prix(
            f"Câble supplémentaire au-delà de 5 m — cheminement simple ({_num(metres_sup)} m)",
            "recharge_metre_supplementaire", metres_sup, "m", RECHARGE_PRIX_METRE,
        ))


def _date_devis(valeur):
    """Date ISO (AAAA-MM-JJ) si lisible, sinon None : une date libre ne déclenche aucune règle."""
    if not isinstance(valeur, str):
        return None
    try:
        return date.fromisoformat(valeur.strip()[:10])
    except ValueError:
        return None


def _verifier_conformite_iso(visites_in):
    """Devis daté du 1er janvier 2027 ou après : une borne doit justifier ISO 15118-20."""
    for n, v in enumerate(visites_in, start=1):
        if not isinstance(v, dict):
            continue
        for i, p in enumerate(v.get("prestations") or [], start=1):
            if isinstance(p, dict) and p.get("type") in RECHARGE \
                    and p.get("type") != "recharge_prise_renforcee" \
                    and p.get("conformite_iso_15118_20") is not True:
                raise BlocageDevis(
                    "conformite_iso_a_prouver",
                    f"Visite {n}, ligne {i} : devis daté du {CONFORMITE_ISO_15118_20_A_PARTIR_DE:%d/%m/%Y} "
                    "ou après — la borne doit justifier la conformité ISO 15118-20 "
                    "(conformite_iso_15118_20=true) avant chiffrage.",
                    {"visite": n, "ligne": i, "type": p.get("type")},
                )


def calculer_visite(visite, index=1):
    """Calcule une visite (un seul déplacement, minimum d'intervention appliqué à la visite)."""
    if not isinstance(visite, dict):
        raise BlocageDevis("visite_invalide", f"Visite {index} illisible.", {"visite": index})
    for interdit in ("prix", "montant", "total", "tarif", "deplacement_eur"):
        if visite.get(interdit) is not None:
            raise BlocageDevis(
                "champ_prix_interdit",
                f"Visite {index} : le champ '{interdit}' n'est pas admis, le prix vient du moteur.",
                {"visite": index, "champ": interdit},
            )
    prestations = visite.get("prestations")
    if not isinstance(prestations, list) or not prestations:
        raise BlocageDevis(
            "prestations_manquantes", f"Visite {index} : aucune ligne de prestation fournie.",
            {"visite": index},
        )
    types = {p.get("type") for p in prestations if isinstance(p, dict)}
    distant = "informatique_distance" in types
    if distant and types != {"informatique_distance"}:
        raise BlocageDevis("visite_mixte_distance", "L’assistance à distance doit être une visite distincte.")
    if distant and visite.get("distance_km") is not None and _d(visite["distance_km"]) != 0:
        raise BlocageDevis("distance_invalide", "Aucun déplacement pour une assistance à distance.")
    if not distant and visite.get("distance_km") is None:
        raise BlocageDevis(
            "distance_manquante",
            f"Visite {index} : distance (km) non fournie, déplacement non chiffrable.",
            {"visite": index},
        )

    lignes = []
    a_confirmer = []
    points_pose_seule = 0
    pose_seule_lignes = []

    # 1) Lignes élémentaires
    for i, p in enumerate(prestations, start=1):
        typ = _verifier_ligne(p, i)

        if typ in RECHARGE:
            _ligne_recharge(p, i, typ, index, lignes, a_confirmer)
            continue

        if typ in HORS_GRILLE:
            libelle = p.get("description") or HORS_GRILLE[typ]
            ligne, msg = _ligne_a_confirmer(
                f"{libelle} — sur devis (hors grille validée)", typ,
                f"Visite {index}, ligne {i} : {libelle.lower()} non chiffré, devis sur mesure requis.",
            )
            lignes.append(ligne)
            a_confirmer.append(msg)
            continue

        if typ == "pose_seule":
            qte = _quantite_entiere(p, i, typ)
            points_pose_seule += qte
            pose_seule_lignes.append((i, p, qte))
            continue

        if typ == "fourni_posee_standard":
            qte = _quantite_entiere(p, i, typ)
            _libelle, pu, unite = BAREME[typ]
            lignes.append(_ligne_prix(
                "Fourniture et pose d’un appareillage standard (Legrand) sur point existant — sans dégressivité",
                typ, qte, unite, pu,
            ))
            continue

        if typ in ("electricite", "bricolage", "informatique_domicile", "informatique_distance"):
            duree = _duree_heures(p, i, typ)
            _libelle, pu, unite = BAREME[typ]
            lignes.append(_ligne_prix(
                p.get("description") or BAREME[typ][0], typ, duree, unite, pu,
            ))
            continue

        if typ == "panne":
            qte = _d(p.get("quantite"))
            if qte != Decimal("1"):
                raise BlocageDevis(
                    "panne_quantite",
                    "Ligne panne : forfait unique de 135 EUR jusqu’à 2 h, quantité attendue = 1.",
                    {"ligne": i, "quantite": str(qte)},
                )
            duree = _duree_heures(p, i, typ) if p.get("duree_h") is not None else Decimal("1")
            _libelle, pu, unite = BAREME[typ]
            lignes.append(_ligne_prix(BAREME[typ][0], typ, 1, unite, pu))
            if duree > DUREE_FORFAIT_PANNE:
                heures_sup = duree - DUREE_FORFAIT_PANNE
                if p.get("accord_heure_sup") is True:
                    tranches = (heures_sup / TRANCHE_PANNE_HEURES).to_integral_value(rounding=ROUND_CEILING)
                    lignes.append(_ligne_prix(
                        HEURE_SUPPLEMENTAIRE_LIBELLE,
                        "panne_heure_sup", tranches, "tranche", TRANCHE_PANNE_PRIX,
                    ))
                else:
                    ligne, msg = _ligne_a_confirmer(
                        "Recherche de panne au-delà de 2 h — tranches supplémentaires de 15 minutes à confirmer après accord",
                        "panne_heure_sup",
                        f"Visite {index} : {heures_sup} h supplémentaire(s) de recherche de panne non facturées "
                        "sans accord préalable du client.",
                        {"heures_supplementaires": _num(heures_sup)},
                    )
                    lignes.append(ligne)
                    a_confirmer.append(msg)
            continue

    # 2) Pose seule : 1er point à 95 EUR, chaque point supplémentaire de la visite à 55 EUR.
    if points_pose_seule:
        premier = True
        for _i, p, qte in pose_seule_lignes:
            reste = qte
            while reste > 0:
                if premier:
                    lignes.append(_ligne_prix(
                        p.get("description") or BAREME["pose_seule"][0],
                        "pose_seule", 1, "point", BAREME["pose_seule"][1],
                    ))
                    premier = False
                else:
                    lignes.append(_ligne_prix(
                        POINT_SUPPLEMENTAIRE_LIBELLE, "point_supplementaire", 1, "point",
                        POINT_SUPPLEMENTAIRE,
                    ))
                reste -= 1

    sous_total = sum((_euros(l["montant_net"]) for l in lignes if l.get("montant_net") is not None),
                     Decimal("0.00"))

    # 3) Déplacement : un seul par visite, calculé par le moteur (jamais saisi).
    dist = 0 if distant else visite.get("distance_km")
    mont_dep, statut_dep = deplacement_du_km(dist)
    if distant:
        dep_net = Decimal("0.00")
    elif statut_dep == "a_confirmer":
        lignes.append({
            "designation": "Déplacement au-delà de 50 km — À CONFIRMER (non chiffré, devis sur mesure)",
            "type": "deplacement",
            "quantite": None,
            "unite": "km",
            "distance_km": _num(dist),
            "prix_unitaire_net": None,
            "montant_net": None,
            "a_confirmer": True,
        })
        a_confirmer.append(
            f"Visite {index} : déplacement pour {dist} km, au-delà de 50 km — montant à confirmer (règle non chiffrée)."
        )
        dep_net = Decimal("0.00")
    else:
        dep_net = _euros(mont_dep)
        lignes.append({
            "designation": ("Déplacement (offert jusqu’à 30 km)"
                            if statut_dep == "offert"
                            else f"Déplacement {dist} km (forfait {libelle_tranche(dist)})"),
            "type": "deplacement",
            "quantite": None,
            "unite": "km",
            "distance_km": _num(dist),
            "prix_unitaire_net": _num(dep_net),
            "montant_net": _num(dep_net),
        })

    # 4) Minimum d'intervention 95 EUR, déplacement inclus, par visite.
    ajustement = Decimal("0.00")
    if types & {"bricolage", "informatique_domicile"} and sous_total > 0 and (sous_total + dep_net) < MINIMUM_INTERVENTION:
        ajustement = _euros(MINIMUM_INTERVENTION - (sous_total + dep_net))
        lignes.append({
            "designation": "Complément pour atteindre le minimum d’intervention de 95 € (déplacement inclus)",
            "type": "minimum_intervention",
            "quantite": 1,
            "unite": "forfait",
            "prix_unitaire_net": _num(ajustement),
            "montant_net": _num(ajustement),
        })

    total_visite = _euros(sous_total + dep_net + ajustement)
    return {
        "visite": index,
        "lignes": lignes,
        "sous_total_prestations_net": _num(sous_total),
        "deplacement_net": _num(dep_net),
        "minimum_intervention_complement_net": _num(ajustement),
        "total_visite_net": _num(total_visite),
        "total_visite_partiel": bool(a_confirmer),
        "a_confirmer": a_confirmer,
    }


def calculer(entree):
    """Calcule un devis complet (une ou plusieurs visites distinctes)."""
    if not isinstance(entree, dict):
        raise BlocageDevis("entree_invalide", "L’entrée doit être un dict structuré.")
    for interdit in ("prix", "montant", "total", "tarif"):
        if entree.get(interdit) is not None:
            raise BlocageDevis(
                "champ_prix_interdit",
                f"Le champ '{interdit}' n’est pas admis en entrée : le prix vient du moteur.",
            )

    visites_in = entree.get("visites")
    if visites_in is None:
        # Raccourci : une seule visite décrite à la racine.
        if entree.get("prestations") is not None:
            visites_in = [{"prestations": entree.get("prestations"),
                           "distance_km": entree.get("distance_km"),
                           "adresse": entree.get("adresse")}]
        else:
            raise BlocageDevis("visites_manquantes", "Aucune visite ni prestation fournie.")
    if not isinstance(visites_in, list) or not visites_in:
        raise BlocageDevis("visites_manquantes", "La liste des visites est vide.")

    visites, a_confirmer = [], []
    date_devis = _date_devis(entree.get("date"))
    if date_devis is not None and date_devis >= CONFORMITE_ISO_15118_20_A_PARTIR_DE:
        _verifier_conformite_iso(visites_in)
    for n, v in enumerate(visites_in, start=1):
        res = calculer_visite(v, index=n)
        visites.append(res)
        a_confirmer.extend(res["a_confirmer"])

    total = sum((_euros(v["total_visite_net"]) for v in visites), Decimal("0.00"))
    total_partiel = any(v["total_visite_partiel"] for v in visites)

    # Mentions obligatoires : on n'invente aucune donnée manquante.
    a_completer = []
    client = entree.get("client") or {}
    if not (client.get("nom") or "").strip():
        a_completer.append("nom du client")
    if not (client.get("adresse") or "").strip():
        a_completer.append("adresse du client")
    numero = (entree.get("devis_numero") or "").strip()
    if not numero:
        a_completer.append("numéro de devis")
    date = (entree.get("date") or "").strip()
    if not date:
        a_completer.append("date du devis")
    validite = (entree.get("validite") or "").strip()
    if not validite:
        a_completer.append("durée de validité")
    paiement = (entree.get("conditions_paiement") or "").strip()
    if not paiement:
        a_completer.append("conditions de paiement")

    return {
        "statut": "brouillon_a_valider" if not a_completer and not a_confirmer else "brouillon_incomplet",
        "brouillon": True,
        "emetteur": IDENTITE,
        "client": {
            "nom": (client.get("nom") or "À COMPLÉTER").strip(),
            "adresse": (client.get("adresse") or "À COMPLÉTER").strip(),
        },
        "devis_numero": numero or "À ATTRIBUER",
        "date": date or "À COMPLÉTER",
        "visites": visites,
        "lignes": [l for v in visites for l in v["lignes"]],
        "total_visites": len(visites),
        "prix_net_total": _num(total),
        "prix_net_total_partiel": total_partiel,
        "tva": MENTION_TVA,
        "mention_tva": MENTION_TVA,
        "devis_gratuit": True,
        "validite": validite or "À COMPLÉTER (donnée non fournie)",
        "conditions_paiement": paiement or "À COMPLÉTER (donnée non fournie)",
        "bon_pour_accord": "Bon pour accord : date et signature du client",
        "mentions_a_confirmer": a_confirmer,
        "champs_a_completer": a_completer,
    }


def _fr(x):
    return f"{x:.2f}".replace(".", ",")


def rendre_texte(devis):
    """Rendu lisible du devis (brouillon)."""
    L = []
    L.append("DEVIS (BROUILLON — à valider avant tout envoi)")
    L.append("=" * 52)
    L.append(f"Émetteur : {devis['emetteur']['nom']}")
    L.append(f"           {devis['emetteur']['adresse']} — {devis['emetteur']['siret']}")
    L.append(f"Devis n° : {devis['devis_numero']}    Date : {devis['date']}")
    L.append(f"Client : {devis['client']['nom']} — {devis['client']['adresse']}")
    for v in devis["visites"]:
        L.append("-" * 52)
        L.append(f"Visite {v['visite']}")
        for l in v["lignes"]:
            if l["montant_net"] is None:
                L.append(f"- {l['designation']} : À CONFIRMER")
            elif l["quantite"] is None:
                L.append(f"- {l['designation']} : {_fr(l['montant_net'])} €")
            else:
                q = f"{l['quantite']:g}".replace(".", ",") if isinstance(l["quantite"], float) else l["quantite"]
                L.append(
                    f"- {l['designation']} : {q} {l['unite']} x {_fr(l['prix_unitaire_net'])} € "
                    f"= {_fr(l['montant_net'])} €"
                )
        L.append(f"Total visite {v['visite']} : {_fr(v['total_visite_net'])} €"
                 + (" (PARTIEL)" if v["total_visite_partiel"] else ""))
    L.append("=" * 52)
    L.append(f"Total net : {_fr(devis['prix_net_total'])} €"
             + (" (PARTIEL)" if devis["prix_net_total_partiel"] else ""))
    L.append(f"TVA : {devis['mention_tva']}")
    L.append("Devis gratuit.")
    L.append(f"Validité : {devis['validite']}")
    L.append(f"Paiement : {devis['conditions_paiement']}")
    L.append(devis["bon_pour_accord"])
    for m in devis["mentions_a_confirmer"]:
        L.append(f"À CONFIRMER : {m}")
    for c in devis["champs_a_completer"]:
        L.append(f"À COMPLÉTER : {c}")
    return "\n".join(L)


def calculer_json(entree):
    """Sortie stable : json canonique (clefs triées, sans espaces)."""
    return json.dumps(calculer(entree), ensure_ascii=False, sort_keys=True, separators=(",", ":"))


if __name__ == "__main__":  # pragma: no cover
    import sys

    entree = json.loads(sys.argv[1]) if len(sys.argv) > 1 else json.load(sys.stdin)
    print(rendre_texte(calculer(entree)))
