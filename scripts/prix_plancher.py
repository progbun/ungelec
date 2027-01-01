#!/usr/bin/env python3
"""Prix plancher IRVE : minimum rentable, cotisations sociales comprises.

Micro-entreprise en franchise de TVA (art. L. 233-3 du CIBS) : les achats sont des
couts TTC non recuperables, le prix affiche est deja le prix final paye par le
client, comparable a un prix TTC d'un concurrent assujetti.

Activite mixte declaree a l'Urssaf :
  - vente de marchandises (materiel revendu) ......... 12,3 %
  - prestation de services BIC (main-d'oeuvre) ....... 21,2 %
  - contribution formation professionnelle artisan ... 0,3 %
Source des taux : service-public.fr F37353, releve 2026.

Critere de rentabilite retenu : la main-d'oeuvre doit laisser au moins
REMUN_H_NET euros nets par heure apres cotisations, dans le pire cas de cout
materiel et de duree de chantier.

Usage : python scripts/prix_plancher.py            (scenario activite mixte)
        python scripts/prix_plancher.py --flat     (tout a 21,2 %, prudent)
"""
import sys

from cout_irve import CAS, TAUX_HORAIRE

COT_MARCHANDISE = 0.123
COT_SERVICE = 0.212
CFP_ARTISAN = 0.003
REMUN_H_NET = 60.0          # plancher de remuneration nette de l'heure
FLAT_SERVICE = "--flat" in sys.argv

# Prix affiches sur le site ("a partir de"), pour comparaison
AFFICHE = {
    0: 459,
    1: 519,
    2: 1690,
    3: 810,
}

# Releve marche local (Ain / Bourg-en-Bresse / Amberieu), decembre 2026, TTC
MARCHE = {
    0: ("prise renforcee 3,7 kW", 500, 1000,
        "comparateur-borne-recharge.fr/ain/bourg-en-bresse (allotravaux : 500-700)"),
    1: ("prise renforcee 3,7 kW, protection a creer", 600, 1000,
        "allotravaux +200-300 EUR de tableau ; lesartisanspros 890 EUR fournie et posee"),
    2: ("borne murale 3,7-7,4 kW fournie et posee", 1200, 2500,
        "comparateur Bourg 1200-2500 ; maborne Ain 1200-2000 ; simulateur-renov Ain 1200-1900"),
    3: ("pose seule d'une borne fournie", 700, 1200,
        "devis 4 lignes comparateur Bourg : main-d'oeuvre + protections 330-650 EUR, sans borne"),
}


def plancher(cout_materiel_haut, heures_haut):
    """Prix minimum pour que la main-d'oeuvre rapporte REMUN_H_NET net/h."""
    part_mo = TAUX_HORAIRE * heures_haut          # chiffre d'affaires main-d'oeuvre
    cot_sur_mo = (COT_SERVICE + CFP_ARTISAN) * part_mo
    if FLAT_SERVICE:
        p = (cout_materiel_haut + REMUN_H_NET * heures_haut + cot_sur_mo) / (1 - COT_SERVICE - CFP_ARTISAN)
        return p, "tout le chiffre d'affaires a 21,2 %"
    # P - 0,123(P - part_mo) - 0,215 part_mo - M = REMUN_H_NET * h
    p = (cout_materiel_haut + REMUN_H_NET * heures_haut + cot_sur_mo - COT_MARCHANDISE * part_mo) / (1 - COT_MARCHANDISE - CFP_ARTISAN)
    return p, "vente 12,3 % / service 21,2 %"


def arrondi(x):
    """Arrondi commercial au multiple de 10 superieur."""
    return int(-(-x // 10) * 10)


def net_par_heure(prix, cout_materiel_haut, heures_haut):
    part_mo = min(TAUX_HORAIRE * heures_haut, prix)
    part_march = max(prix - part_mo, 0)
    if FLAT_SERVICE:
        cot = COT_SERVICE * prix + CFP_ARTISAN * prix
    else:
        cot = COT_SERVICE * part_mo + COT_MARCHANDISE * part_march + CFP_ARTISAN * prix
    net = prix - cout_materiel_haut - cot
    return net / heures_haut, net


if __name__ == "__main__":
    p0, methode = plancher(0, 0)
    print(f"Plancher de remuneration : {REMUN_H_NET:.0f} EUR net/h — cotisations : {methode}\n")
    print(f"{'Prestation':52} {'cout haut':>9} {'plancher':>9} {'affiche':>8} {'net/h pire':>10}")
    for i, (nom, c) in enumerate(CAS):
        m_haut = c["total"][1] - c["mo"][1]
        h = c["heures"][1]
        p, _ = plancher(m_haut, h)
        aff = AFFICHE[i]
        n, net = net_par_heure(aff, m_haut, h)
        print(f"{nom[:52]:52} {m_haut:9.0f} {arrondi(p):9d} {aff:8d} {n:10.0f}")
    print("\n== Comparaison marche local (TTC, pose comprise)")
    for i, (lib, bas, haut, src) in MARCHE.items():
        aff = AFFICHE[i]
        pos = "dans la fourchette" if bas <= aff <= haut else ("sous le marche" if aff < bas else "au-dessus")
        print(f"- {lib} : {bas}-{haut} EUR | UNGELEC a partir de {aff} EUR -> {pos}")
        print(f"    source : {src}")
