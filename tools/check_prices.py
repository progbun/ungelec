# -*- coding: utf-8 -*-
"""check_prices.py - verifie le referentiel tarifaire (lecture seule, aucun prix modifie).

Modele documente (docs/recette-20261215.md ligne 35) :
    franchise de TVA, cotisations 21,2 % service + 0,3 % CFP => NET = 0,785 x (prix - materiel)
    plancher de remuneration = 60 EUR net/h

Controles :
  A. net_par_heure_eur   = 0,785 x (prix_affiche_eur - materiel_eur) / duree_h
  B. verdict             = SOUS PLANCHER si net < plancher, sinon OK
  C. prix_minimum_plancher = plancher x duree / 0,785 + materiel
  D. chaque prix du CSV figure dans la page referentiel (tarifs.html)
  E. chaque prix publie sur les autres pages figure aussi dans tarifs.html
  F. grille validee le 18/12/2026 (issue #100) : chaque cas exige sort du moteur
     tools/devis_moteur.py, seule source de verite (montant et caractere partiel)
  G. la grille publiee (tarifs.html et pages tarifees) porte les libelles et montants
     de cette grille validee (controle en lecture seule, aucun montant modifie)

Code retour 1 si au moins un FAIL.
"""
from __future__ import annotations

import argparse
import csv
import glob
import html as _html
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import devis_moteur as dm  # noqa: E402

NET_FACTOR = 0.785  # 1 - 21,2 % cotisations service - 0,3 % CFP
TOL = 0.02


def load_rows(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f, delimiter=";"):
            yield {k.strip(): (v or "").strip() for k, v in r.items() if k}


def fnum(s):
    return float(str(s).replace(",", ".").replace(" ", "").replace("EUR", ""))


# montants publies qui ne sont pas des tarifs (seuil commercial, mention legale)
NOT_TARIFF = {120: "seuil légal de conservation de contrat"}
HISTORICAL_AID = {"conseil-budget-borne-recharge.html": {500.0, 1000.0, 1660.0, 12500.0}}


def money_set(html):
    """Montants en euros d'une page HTML : balises retirees, milliers fusionnes."""
    txt = _html.unescape(re.sub(r"<[^>]+>", " ", html)).replace("\xa0", " ").replace("\u202f", " ")
    out = set()
    for m in re.finditer(r"(\d{1,3}(?:[ ]\d{3})+|\d{1,5})\s*€", txt):
        out.add(float(m.group(1).replace(" ", "")))
    return out


def texte_page(html):
    """Texte visible normalise d'une page HTML (espaces insecables -> espaces)."""
    txt = _html.unescape(re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", html, flags=re.S | re.I))
    return re.sub(r"\s+", " ", txt).replace("\xa0", " ").replace("\u202f", " ")


# ---------------------------------------------------------------------------
# Grille tarifaire validee le 18/12/2026 (issue #100).
# Chaque cas est (libelle, entree du moteur, total attendu en EUR, partiel attendu).
# Aucun montant n'est ecrit ici « a la main » pour les pages : le moteur fait foi et
# les pages sont controlees sur les libelles/montants publies (controle G).
# ---------------------------------------------------------------------------
def _v(distance, *prestations):
    return {"distance_km": distance, "prestations": list(prestations)}


GRILLE_VALIDEE = [
    # Pose seule : 1er point 95 EUR, chaque point supplementaire 55 EUR, meme visite, meme adresse.
    ("pose seule 1 point a 10 km (minimum 95 EUR deplacement inclus)",
     {"visites": [_v(10, {"type": "pose_seule", "quantite": 1})]}, 95.0, False),
    ("pose seule 2 points a 10 km", {"visites": [_v(10, {"type": "pose_seule", "quantite": 2})]}, 150.0, False),
    ("pose seule 3 points a 10 km", {"visites": [_v(10, {"type": "pose_seule", "quantite": 3})]}, 205.0, False),
    ("pose seule 4 points a 10 km", {"visites": [_v(10, {"type": "pose_seule", "quantite": 4})]}, 260.0, False),
    ("pose seule 5 points a 10 km", {"visites": [_v(10, {"type": "pose_seule", "quantite": 5})]}, 315.0, False),
    ("pose seule 10 points a 10 km", {"visites": [_v(10, {"type": "pose_seule", "quantite": 10})]}, 590.0, False),
    # Bareme de deplacement : 2 points a 35/40 km = 175 EUR ; a 40,01/50 km = 195 EUR.
    ("pose seule 2 points a 35 km", {"visites": [_v(35, {"type": "pose_seule", "quantite": 2})]}, 175.0, False),
    ("pose seule 2 points a 40 km", {"visites": [_v(40, {"type": "pose_seule", "quantite": 2})]}, 175.0, False),
    ("pose seule 2 points a 40,01 km", {"visites": [_v(40.01, {"type": "pose_seule", "quantite": 2})]}, 195.0, False),
    ("pose seule 2 points a 50 km", {"visites": [_v(50, {"type": "pose_seule", "quantite": 2})]}, 195.0, False),
    ("pose seule 2 points a 50,01 km : sur devis, total partiel sans deplacement chiffre",
     {"visites": [_v(50.01, {"type": "pose_seule", "quantite": 2})]}, 150.0, True),
    # Deux visites distinctes, 1 point chacune : 95 + 95 = 190 EUR.
    ("deux visites distinctes, 1 point chacune a moins de 30 km",
     {"visites": [_v(12, {"type": "pose_seule", "quantite": 1}),
                  _v(28, {"type": "pose_seule", "quantite": 1})]}, 190.0, False),
    ("pose seule 1 point a 40 km (95 + 25)", {"visites": [_v(40, {"type": "pose_seule", "quantite": 1})]}, 120.0, False),
    # Panne : 135 EUR jusqu'a 2 h, puis 70 EUR/h au prorata du temps supplémentaire apres accord.
    ("panne jusqu'a 2 h + pose 1 point a 35 km (135 + 95 + 25)",
     {"visites": [_v(35, {"type": "panne", "quantite": 1, "duree_h": 2},
                      {"type": "pose_seule", "quantite": 1})]}, 255.0, False),
    ("panne 2 h 30 a 10 km avec accord heure supplementaire (135 + 35)",
     {"visites": [_v(10, {"type": "panne", "quantite": 1, "duree_h": 2.5, "accord_heure_sup": True})]}, 170.0, False),
    ("panne 2 h 30 a 10 km sans accord : heures sup non facturees, total partiel",
     {"visites": [_v(10, {"type": "panne", "quantite": 1, "duree_h": 2.5})]}, 135.0, True),
    # Taux horaires au prorata : aucun minimum en électricité.
    ("electricite 0,5 h a 10 km", {"visites": [_v(10, {"type": "electricite", "duree_h": 0.5})]}, 35.0, False),
    ("electricite 1 h a 10 km", {"visites": [_v(10, {"type": "electricite", "duree_h": 1})]}, 70.0, False),
    ("electricite 0,5 h a 35 km", {"visites": [_v(35, {"type": "electricite", "duree_h": 0.5})]}, 60.0, False),
    ("electricite 1 h 30 a 10 km (70 EUR/h)", {"visites": [_v(10, {"type": "electricite", "duree_h": 1.5})]}, 105.0, False),
    ("electricite 2 h a 50 km (140 + 45)", {"visites": [_v(50, {"type": "electricite", "duree_h": 2})]}, 185.0, False),
    ("bricolage 1 h a 35 km (50 + 25 -> minimum 95)",
     {"visites": [_v(35, {"type": "bricolage", "duree_h": 1})]}, 95.0, False),
    ("bricolage 0,5 h a 10 km (minimum 95 EUR)", {"visites": [_v(10, {"type": "bricolage", "duree_h": 0.5})]}, 95.0, False),
    # Fourni-pose : 110 EUR par point, AUCUNE degressivite (ni 55 EUR ni palier).
    ("fourni-pose 3 points a 10 km (330 EUR, sans degressivite)",
     {"visites": [_v(10, {"type": "fourni_posee_standard", "quantite": 3})]}, 330.0, False),
    ("fourni-pose 10 points a 10 km (1100 EUR, sans degressivite)",
     {"visites": [_v(10, {"type": "fourni_posee_standard", "quantite": 10})]}, 1100.0, False),
    ("fourni-pose 1 point + 2 points pose seule a 30 km (110 + 95 + 55)",
     {"visites": [_v(30, {"type": "fourni_posee_standard", "quantite": 1},
                      {"type": "pose_seule", "quantite": 2})]}, 260.0, False),
    # Deplacement seul + pose.
    ("deplacement 45 km + pose 1 point (95 + 45)",
     {"visites": [_v(45, {"type": "pose_seule", "quantite": 1})]}, 140.0, False),
]

# Bornes du bareme de deplacement (zone gratuite <= 30 km inchangee).
BORNES_DEPLACEMENT = [
    (0, 0.0, "offert"), (30, 0.0, "offert"), (30.01, 25.0, "facture"),
    (40, 25.0, "facture"), (40.01, 45.0, "facture"), (50, 45.0, "facture"),
]

# Fragments publies attendus, par page (texte visible normalise).
GRILLE_PUBLIEE = {
    "tarifs.html": [
        "95 €", "55 € / point", "dès 110 € / point, sans dégressivité",
        "70 € / h", "50 € / h",
        "135 € forfait jusqu’à 2 h, puis 70 €/h au prorata du temps supplémentaire après accord",
        "Minimum d’intervention en petit bricolage et multiservices (déplacement inclus, un seul déplacement par visite)",
        "1 point 95 €, 2 points 150 €, 3 points 205 €, 5 points 315 €",
        "Jusqu’à 30 km par la route", "Plus de 30 km et jusqu’à 40 km", "25 €",
        "Plus de 40 km et jusqu’à 50 km", "45 €", "Au-delà de 50 km", "Sur devis",
    ],
    "index.html": ["95 € le premier point", "55 € par point standard supplémentaire", "95 €"],
    "faq.html": ["95 € pour le premier point", "55 € par point standard supplémentaire",
                 "minimum d’intervention est de 95 €, déplacement inclus"],
    "electricite.html": ["70 € / h au prorata", "95 € pour le premier point"],
    "depannage-electrique.html": ["95 € pour le premier point", "55 € par point standard supplémentaire"],
    "zone.html": ["30 km", "25 €", "45 €", "Sur devis"],
}

# Montants de la grille qui DOIVENT etre presents dans tarifs.html (sans les reecrire).
MONTANTS_GRILLE_TARIFS = {95.0, 55.0, 110.0, 70.0, 50.0, 135.0, 25.0, 45.0, 150.0, 205.0, 315.0}


def check_grille_validee():
    """Controles F (moteur) et G (pages) de la grille validee du 18/12/2026."""
    fails, checks = [], 0

    for libelle, entree, attendu, partiel in GRILLE_VALIDEE:
        checks += 1
        try:
            d = dm.calculer(entree)
        except Exception as e:  # moteur bloquant : echec explicite, jamais de contournement
            fails.append("F %-58s moteur en erreur : %s" % (libelle, e))
            continue
        obtenu = float(d["prix_net_total"])
        obtenu_partiel = bool(d["prix_net_total_partiel"])
        if abs(obtenu - attendu) > TOL or obtenu_partiel != partiel:
            fails.append("F %-58s attendu %g EUR (partiel=%s), moteur %g EUR (partiel=%s)"
                         % (libelle, attendu, partiel, obtenu, obtenu_partiel))

    for km, attendu, statut in BORNES_DEPLACEMENT:
        checks += 1
        montant, st = dm.deplacement_du_km(km)
        if st != statut or montant is None or abs(float(montant) - attendu) > TOL:
            fails.append("F deplacement %g km : attendu %g EUR (%s), moteur %s (%s)"
                         % (km, attendu, statut, montant, st))

    checks += 1
    montant, st = dm.deplacement_du_km(50.01)
    if montant is not None or st != "a_confirmer":
        fails.append("F deplacement 50,01 km : doit rester sur devis sans montant (moteur %s, %s)"
                     % (montant, st))

    # G. La grille publiee correspond au moteur, libelles et montants.
    for page, fragments in GRILLE_PUBLIEE.items():
        chemin = os.path.join(ROOT, page)
        if not os.path.exists(chemin):
            checks += 1
            fails.append("G page absente : %s" % page)
            continue
        txt = texte_page(open(chemin, encoding="utf-8", errors="ignore").read())
        for frag in fragments:
            checks += 1
            if frag not in txt:
                fails.append("G %-24s fragment absent : %r" % (page, frag))

    chemin = os.path.join(ROOT, "tarifs.html")
    if os.path.exists(chemin):
        presents = money_set(open(chemin, encoding="utf-8", errors="ignore").read())
        for attendu in sorted(MONTANTS_GRILLE_TARIFS):
            checks += 1
            if round(attendu, 2) not in {round(v, 2) for v in presents}:
                fails.append("G tarifs.html montant de la grille %g EUR absent" % attendu)
    return checks, fails


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default=os.path.join(ROOT, "docs", "recette-rentabilite-20261215.csv"))
    ap.add_argument("--source", default=os.path.join(ROOT, "tarifs.html"))
    ap.add_argument("--pages", default=os.path.join(ROOT, "*.html"))
    a = ap.parse_args()

    fails, checks = [], 0
    rows = list(load_rows(a.csv))
    if not rows:
        print("FAIL csv vide ou illisible:", a.csv)
        return 1

    for r in rows:
        nom = r.get("prestation", "?")
        prix, duree, mat = fnum(r["prix_affiche_eur"]), fnum(r["duree_h"]), fnum(r["materiel_eur"])
        net, plancher = fnum(r["net_par_heure_eur"]), fnum(r["plancher_net_h_eur"])

        checks += 1
        calc = NET_FACTOR * (prix - mat) / duree if duree else float("nan")
        if abs(calc - net) > TOL:
            fails.append("A %-45s net/h = %.2f attendu, CSV %.2f" % (nom, calc, net))

        checks += 1
        attendu = "SOUS PLANCHER" if net < plancher - 1e-9 else "OK"
        if r.get("verdict", "").upper() != attendu:
            fails.append("B %-45s verdict %r, attendu %s" % (nom, r.get("verdict"), attendu))

        checks += 1
        mini = plancher * duree / NET_FACTOR + mat
        if abs(mini - fnum(r["prix_minimum_pour_plancher_eur"])) > TOL:
            fails.append("C %-45s prix plancher %.2f attendu, CSV %s" % (nom, mini, r["prix_minimum_pour_plancher_eur"]))

    src_set = money_set(open(a.source, encoding="utf-8", errors="ignore").read()) if os.path.exists(a.source) else set()
    src_rounded = {round(v, 2) for v in src_set}
    for r in rows:
        checks += 1
        p = fnum(r["prix_affiche_eur"])
        if round(p, 2) not in src_rounded:
            fails.append("D %-45s %g EUR absent de %s" % (r["prestation"], p, os.path.basename(a.source)))

    manquants = {}
    for page in glob.glob(a.pages):
        if os.path.abspath(page) == os.path.abspath(a.source):
            continue
        raw = open(page, encoding="utf-8", errors="ignore").read()
        if os.path.basename(page).endswith("-preview.html") and "noindex" in raw[:2000].lower():
            continue
        for v in money_set(raw):
            if v in HISTORICAL_AID.get(os.path.basename(page), set()):
                continue
            if round(v, 2) not in {round(x, 2) for x in src_set} and int(v) not in NOT_TARIFF:
                manquants.setdefault(v, set()).add(os.path.basename(page))
    checks += 1
    if manquants:
        fails.append("E prix publies hors referentiel : " + ", ".join(
            "%g EUR (%s)" % (v, ",".join(sorted(p))[:50]) for v, p in sorted(manquants.items())))

    # F + G. Grille validee le 18/12/2026 (issue #100) : moteur puis pages.
    c_grille, f_grille = check_grille_validee()
    checks += c_grille
    fails.extend(f_grille)

    for f in fails:
        print("FAIL", f)
    print("CHECKS: %d, %d echec(s)" % (checks, len(fails)))
    if not fails:
        print("PASS referentiel coherent : %d lignes au modele 0,785, prix tous presents dans %s, aucun prix orphelin ; "
              "grille validee du 18/12 verifiee : %d cas moteur + %d bornes deplacement + grille publiee"
              % (len(rows), os.path.basename(a.source), len(GRILLE_VALIDEE), len(BORNES_DEPLACEMENT) + 1))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
