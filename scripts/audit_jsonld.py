#!/usr/bin/env python3
"""Audit rejouable du JSON-LD des pages publiques d'UNGELEC (site-new#41, S02/S07).

Extrait et valide le JSON-LD de chaque page HTML (racine + /carte/), resume les
champs du bloc #business, puis compare un etat de reference (git rev, avant) a
l'etat courant (apres).

Usage :
    python scripts/audit_jsonld.py                        # etat courant seul
    python scripts/audit_jsonld.py --baseline 5848f3d8    # avant / apres
    python scripts/audit_jsonld.py --baseline HEAD --json out.json

Aucun reseau, aucune ecriture hors --json/--out.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import subprocess
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "scripts"))

from jsonld_business import BUSINESS_ID, business  # noqa: E402

BLOC_RE = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)
CANON = list(business().keys())
CHAMPS_COMPTES = [
    "sameAs",
    "openingHoursSpecification",
    "identifier",
    "logo",
    "legalName",
    "priceRange",
    "streetAddress",
    "areaServed",
]


def pages_html() -> list[str]:
    noms = sorted(p.name for p in RACINE.glob("*.html"))
    if (RACINE / "carte" / "index.html").exists():
        noms.append("carte/index.html")
    return noms


def lire(chemin: str, rev: str | None) -> str | None:
    if rev is None:
        cible = RACINE / chemin
        return cible.read_text(encoding="utf-8") if cible.exists() else None
    res = subprocess.run(
        ["git", "-C", str(RACINE), "show", f"{rev}:{chemin}"],
        capture_output=True,
    )
    if res.returncode != 0:
        return None
    return res.stdout.decode("utf-8")


def extraire(html: str) -> tuple[list[dict], list[str]]:
    """Retourne (blocs JSON valides, erreurs de parsing)."""
    blocs, erreurs = [], []
    for i, corps in enumerate(BLOC_RE.findall(html), 1):
        try:
            blocs.append(json.loads(corps))
        except ValueError as exc:
            erreurs.append(f"bloc {i}: {exc}")
    return blocs, erreurs


def noeuds(bloc: dict) -> list[dict]:
    if isinstance(bloc, dict) and isinstance(bloc.get("@graph"), list):
        return [n for n in bloc["@graph"] if isinstance(n, dict)]
    return [bloc] if isinstance(bloc, dict) else []


def business_de(blocs: list[dict]) -> dict | None:
    for bloc in blocs:
        for noeud in noeuds(bloc):
            if noeud.get("@id") == BUSINESS_ID:
                return noeud
    return None


def empreinte(noeud: dict) -> str:
    canon = {k: noeud.get(k) for k in CANON}
    return hashlib.sha256(
        json.dumps(canon, ensure_ascii=False, sort_keys=True).encode("utf-8")
    ).hexdigest()[:12]


def haversine(a: tuple[float, float], b: tuple[float, float]) -> float:
    lat1, lon1, lat2, lon2 = map(math.radians, (*a, *b))
    h = (math.sin((lat2 - lat1) / 2) ** 2
         + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2)
    return 2 * 6371.0 * math.asin(math.sqrt(h))


def analyser(rev: str | None) -> dict:
    stats = {
        "pages": 0,
        "pages_avec_jsonld": 0,
        "blocs_json": 0,
        "blocs_invalides": 0,
        "pages_business": 0,
        "aggregateRating": 0,
        "telephone_masque": [],
        "champs": {nom: [] for nom in CHAMPS_COMPTES},
        "areaServed_variantes": {},
        "geo": {},
        "empreintes": {},
    }
    detail: dict[str, dict] = {}
    for page in pages_html():
        html = lire(page, rev)
        if html is None:
            continue
        stats["pages"] += 1
        blocs, erreurs = extraire(html)
        stats["blocs_invalides"] += len(erreurs)
        if blocs:
            stats["pages_avec_jsonld"] += 1
        stats["blocs_json"] += len(blocs)
        for bloc in blocs:
            for noeud in noeuds(bloc):
                if "aggregateRating" in noeud:
                    stats["aggregateRating"] += 1
        ent = business_de(blocs)
        detail[page] = {
            "blocs": len(blocs),
            "erreurs": erreurs,
            "business": ent is not None,
            "noeuds": [
                noeud.get("@type") if not isinstance(noeud.get("@type"), list)
                else "+".join(noeud["@type"]) for bloc in blocs for noeud in noeuds(bloc)
            ],
        }
        if ent is None:
            continue
        stats["pages_business"] += 1
        if "*" in str(ent.get("telephone", "")):
            stats["telephone_masque"].append(page)
        for nom in CHAMPS_COMPTES:
            if nom == "streetAddress":
                present = bool((ent.get("address") or {}).get("streetAddress"))
            else:
                present = bool(ent.get(nom))
            if present:
                stats["champs"][nom].append(page)
        villes = tuple(
            (v.get("name") if isinstance(v, dict) else v) for v in (ent.get("areaServed") or [])
        )
        stats["areaServed_variantes"].setdefault(",".join(villes) or "(absent)", []).append(page)
        geo = ent.get("geo") or {}
        cle = f"{geo.get('latitude')},{geo.get('longitude')}"
        stats["geo"].setdefault(cle, []).append(page)
        stats["empreintes"].setdefault(empreinte(ent), []).append(page)
        detail[page]["empreinte"] = empreinte(ent)
        detail[page]["canon"] = {k: ent.get(k) for k in CANON}
    stats["champs"] = {k: len(v) for k, v in stats["champs"].items()}
    stats["areaServed_variantes"] = {k: len(v) for k, v in stats["areaServed_variantes"].items()}
    stats["geo"] = {k: len(v) for k, v in stats["geo"].items()}
    stats["empreintes"] = {k: len(v) for k, v in stats["empreintes"].items()}
    stats["telephone_masque"] = len(stats["telephone_masque"])
    return {"stats": stats, "detail": detail}


def differences(avant: dict, apres: dict) -> list[dict]:
    out = []
    for page in sorted(set(avant["detail"]) | set(apres["detail"])):
        a = avant["detail"].get(page, {})
        b = apres["detail"].get(page, {})
        if a.get("canon") == b.get("canon"):
            continue
        ca, cb = a.get("canon") or {}, b.get("canon") or {}
        champs = sorted(k for k in set(ca) | set(cb) if ca.get(k) != cb.get(k))
        out.append({
            "page": page,
            "champs_modifies": champs,
            "business_avant": bool(a.get("business")),
            "business_apres": bool(b.get("business")),
        })
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--baseline", help="git rev de l'etat avant (ex. 5848f3d8)")
    ap.add_argument("--json", dest="sortie", help="ecrit le rapport JSON dans ce fichier")
    args = ap.parse_args()

    apres = analyser(None)
    rapport = {"apres": apres["stats"]}
    if "geo" in apres["stats"]:
        rapport["distance_geo_ban_km"] = {}
        for cle in apres["stats"]["geo"]:
            latitude, longitude = (float(x) for x in cle.split(","))
            rapport["distance_geo_ban_km"][cle] = round(haversine(
                (latitude, longitude),
                (business()["geo"]["latitude"], business()["geo"]["longitude"]),
            ), 4)
    if args.baseline:
        avant = analyser(args.baseline)
        rapport["baseline"] = args.baseline
        rapport["avant"] = avant["stats"]
        rapport["pages_modifiees"] = differences(avant, apres)

    texte = json.dumps(rapport, ensure_ascii=False, indent=2)
    print(texte)
    if args.sortie:
        Path(args.sortie).write_text(texte + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
