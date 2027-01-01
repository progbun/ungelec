"""Synchronise des fragments statiques sans JavaScript et sans modifier le balisage JSON-LD."""
import argparse
import re
from pathlib import Path
from commercial import TARIFS as T, TVA, CIRCUIT_BORNE
ROOT = Path(__file__).resolve().parents[1]
VALUES = {"tva": TVA, "circuit": CIRCUIT_BORNE,
          "electricite": f"{T['electricite_h']} €/h", "bricolage": f"{T['bricolage_h']} €/h",
          "panne": f"{T['panne']} €", "prise": f"{T['prise_renforcee']}&nbsp;€",
          "borne": f"{T['pose_borne']}&nbsp;€", "metre": f"{T['cable_borne_m']}&nbsp;€ par mètre",
          "inclus": f"{T['cable_inclus_m']}&nbsp;m compris",
          "minimum": f"minimum {T['minimum_domicile']} €",
          "gratuit": f"offert jusqu’à {T['distance_gratuite']} km"}
MARK = re.compile(r"<!-- commercial:(\w+) -->(.*?)<!-- /commercial:\1 -->", re.S)
def render(s):
    return MARK.sub(lambda m: f"<!-- commercial:{m[1]} -->{VALUES[m[1]]}<!-- /commercial:{m[1]} -->",s)
def paths():
    return sorted(ROOT.glob("*.html")) + [ROOT/"carte/index.html"]
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args=parser.parse_args()
    drift=[]
    for p in paths():
        s=p.read_bytes().decode("utf-8")
        updated=render(s)
        if updated!=s:
            drift.append(p.name)
            if not args.check: p.write_bytes(updated.encode("utf-8"))
    if args.check and drift: raise SystemExit("Fragments commerciaux obsolètes : "+", ".join(drift))
    print("Synchronisation commerciale : OK")
if __name__=="__main__": main()
