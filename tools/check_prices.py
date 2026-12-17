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
NET_FACTOR = 0.785  # 1 - 21,2 % cotisations service - 0,3 % CFP
TOL = 0.02


def load_rows(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f, delimiter=";"):
            yield {k.strip(): (v or "").strip() for k, v in r.items() if k}


def fnum(s):
    return float(str(s).replace(",", ".").replace(" ", "").replace("EUR", ""))


# montants publies qui ne sont pas des tarifs (seuil commercial, mention legale)
NOT_TARIFF = {120: "seuil de consommation pour la prime, mention commerciale"}


def money_set(html):
    """Montants en euros d'une page HTML : balises retirees, milliers fusionnes."""
    txt = _html.unescape(re.sub(r"<[^>]+>", " ", html)).replace("\xa0", " ").replace("\u202f", " ")
    out = set()
    for m in re.finditer(r"(\d{1,3}(?:[ ]\d{3})+|\d{1,5})\s*€", txt):
        out.add(float(m.group(1).replace(" ", "")))
    return out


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
        for v in money_set(open(page, encoding="utf-8", errors="ignore").read()):
            if round(v, 2) not in {round(x, 2) for x in src_set} and int(v) not in NOT_TARIFF:
                manquants.setdefault(v, set()).add(os.path.basename(page))
    checks += 1
    if manquants:
        fails.append("E prix publies hors referentiel : " + ", ".join(
            "%g EUR (%s)" % (v, ",".join(sorted(p))[:50]) for v, p in sorted(manquants.items())))

    for f in fails:
        print("FAIL", f)
    print("CHECKS: %d, %d echec(s)" % (checks, len(fails)))
    if not fails:
        print("PASS referentiel coherent : %d lignes au modele 0,785, prix tous presents dans %s, aucun prix orphelin"
              % (len(rows), os.path.basename(a.source)))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
