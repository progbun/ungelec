#!/usr/bin/env python3
"""Chiffrage de revient IRVE (monophasé 3,7 kW) — entreprise en franchise de TVA.

Micro-entreprise non assujettie : les achats sont des coûts TTC, aucune TVA
récupérable, aucun taux à ajouter au prix de vente (art. L. 233-3 du CIBS).

Taux horaire de référence : 70 €/h (grille tarifs de la station).
Prix publiques relevés en décembre 2026 chez les distributeurs (TTC).

Usage : python scripts/cout_irve.py
"""
from dataclasses import dataclass

TAUX_HORAIRE = 70.0


@dataclass
class Poste:
    nom: str
    bas: float
    haut: float


# Relevés prix public TTC (décembre 2026)
PRISE = [
    Poste("Prise renforcée 16 A (Green'up Access)", 89, 108),
    Poste("Disjoncteur 20 A 1P+N", 20, 30),
    Poste("Câble 3G2,5 + gaine, 15 m", 50, 75),
    Poste("Boîte, repérage, petites fournitures", 15, 25),
]
DDR = [Poste("Interrupteur différentiel type A 63 A 30 mA", 120, 180)]
BORNE = [
    Poste("Borne murale 3,7 kW (fournie)", 420, 600),
    Poste("Disjoncteur 20 A 1P+N", 20, 30),
    Poste("Câble 3G2,5 + gaine, 20 m", 65, 95),
    Poste("Boîte, repérage, petites fournitures", 15, 25),
]


def cout(postes, heures_bas, heures_haut, avec_ddr=True):
    p = list(postes) + (DDR if avec_ddr else [])
    mat_bas = sum(x.bas for x in p)
    mat_haut = sum(x.haut for x in p)
    mo_bas = heures_bas * TAUX_HORAIRE
    mo_haut = heures_haut * TAUX_HORAIRE
    return {
        "mat": (mat_bas, mat_haut),
        "mo": (mo_bas, mo_haut),
        "total": (mat_bas + mo_bas, mat_haut + mo_haut),
        "heures": (heures_bas, heures_haut),
    }


CAS = [
    ("Prise renforcée, protection différentielle déjà libre au tableau", cout(PRISE, 2.0, 3.0, avec_ddr=False)),
    ("Prise renforcée + création de la protection différentielle", cout(PRISE, 2.0, 3.0)),
    ("Borne 3,7 kW fournie et posée, protections comprises", cout(BORNE, 3.0, 4.0)),
    ("Pose seule d'une borne fournie par le client, protections comprises",
     cout([p for p in BORNE if not p.nom.startswith("Borne")], 3.0, 4.0)),
]

PRIX_ACTUELS = {
    0: (350, 550),
    1: (350, 550),
    2: (1100, 1600),
    3: (350, 600),
}
# Prix plancher affiche sur le site, calcules par scripts/prix_plancher.py
PROPOSES = {
    0: 459,
    1: 519,
    2: 1690,
    3: 810,
}


def marge(prix, c):
    m_bas = prix[0] - c["total"][1]   # pire cas : prix bas vs coût haut
    m_haut = prix[1] - c["total"][0]  # meilleur cas
    return m_bas, m_haut


def pct(m, prix_ref):
    return 100 * m / prix_ref


if __name__ == "__main__":
    print(f"Taux horaire retenu : {TAUX_HORAIRE:.0f} €/h — prix TTC, franchise de TVA\n")
    for i, (nom, c) in enumerate(CAS):
        print(f"== {nom}")
        print(f"   matériel {c['mat'][0]:.0f}–{c['mat'][1]:.0f} € | main-d'œuvre "
              f"{c['heures'][0]:.0f}–{c['heures'][1]:.0f} h = {c['mo'][0]:.0f}–{c['mo'][1]:.0f} €")
        print(f"   coût de revient {c['total'][0]:.0f}–{c['total'][1]:.0f} €")
        a = PRIX_ACTUELS[i]
        m = marge(a, c)
        print(f"   prix affiché {a[0]}–{a[1]} € : marge pire cas {m[0]:+.0f} € "
              f"({pct(m[0], a[0]):+.0f} %), meilleur cas {m[1]:+.0f} € ({pct(m[1], a[1]):+.0f} %)")
        p = PROPOSES[i]
        m2 = marge((p, p), c)
        print(f"   prix plancher {p} € : marge pire cas {m2[0]:+.0f} € "
              f"({pct(m2[0], p):+.0f} %), meilleur cas {m2[1]:+.0f} € ({pct(m2[1], p):+.0f} %)\n")
