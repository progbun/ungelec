"""Contrôle du référentiel, des pages du sitemap et des preuves de déploiement."""
import argparse, hashlib, html, json, re, urllib.request, xml.etree.ElementTree as ET
from pathlib import Path
from commercial import TVA, CIRCUIT_BORNE, TARIFS as T
from sync_commercial import render
ROOT=Path(__file__).resolve().parents[1]
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    args=parser.parse_args()
    for config in (".htaccess", ".github/workflows/deploy.yml"):
        assert r"\n" not in (ROOT/config).read_text(encoding="utf-8"), f"Sauts de ligne littéraux : {config}"
    pages=[n.text for n in ET.parse(ROOT/"sitemap.xml").iter() if n.tag.endswith("}loc")]
    assert len(pages)==38, f"Sitemap: {len(pages)}"
    for url in pages:
        path=url.removeprefix("https://ungelec.fr/")
        if not path or path.endswith("/"): path+="index.html"
        raw=(ROOT/path).read_bytes()
        s=raw.decode("utf-8")
        assert render(s)==s, path
        visible=html.unescape(re.sub(r"<[^>]*>"," ",s)).replace("\xa0"," ")
        for pattern in [r"article\s+L\.\s*233\s*-\s*3\s+du\s+CIBS", r"sur la fiche Google\s+sur la fiche Google",
                        r"minimum(?: d'intervention)?\s+(?:de\s+)?35\s*€",r"panne[^.]{0,80}60\s*€/h",
                        r"déplacement offert jusqu[’']à 15 km", r"heure supplémentaire entamée"]:
            assert not re.search(pattern,visible,re.I), (path,pattern)
        for obj in re.findall(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>',s,re.S):
            json.loads(obj)
        if path in ("services.html","carte/index.html","recharge-electrique.html"):
            assert "40 A" in visible and "16 A" in visible, path
        if path in ("index.html","tarifs.html"):
            assert "16 A" in visible, path
        if path=="recharge-electrique.html":
            for bad in ("confrère","éligibilité réglementaire","moins de 20 m","Calcul appliqué","disjoncteur 20 A"):
                assert bad not in visible, bad
            assert "12 € par mètre" in visible and "5 m" in visible, path
        if path=="index.html":
            assert TVA in visible and "Prix nets" in visible
        if path=="conseil-budget-borne-recharge.html":
            # Page vérifiée : crédit d'impôt supprimé 2026, prime Advenir active, aides locales à vérifier
            assert "crédit d'impôt" in visible and "Advenir" in visible
        if args.live:
            for dest in (url,url+("?audit=20270101" if "?" not in url else "&audit=20270101")):
                req=urllib.request.Request(dest,headers={"Cache-Control":"no-cache","Accept-Encoding":"identity","User-Agent":"UNGelec-Deploy-Check/1.0"})
                with urllib.request.urlopen(req,timeout=20) as resp:
                    data=resp.read()
                    assert resp.status==200 and hashlib.sha256(data).digest()==hashlib.sha256(raw).digest(),(dest,hashlib.sha256(data).hexdigest(),hashlib.sha256(raw).hexdigest())
            print(path, hashlib.sha256(raw).hexdigest())
    print(f"{len(pages)}/{len(pages)} pages : contrôle commercial {'et production ' if args.live else ''}OK")
if __name__=="__main__": main()
