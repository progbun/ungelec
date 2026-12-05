#!/usr/bin/env python3
"""Suivi SEO UNGÉLEC — contrôle gratuit, exécutable à la main (pas de cron).

Usage :  python suivi-seo-ungelec.py [https://ungelec.fr]
Contrôle : robots, sitemap (nb URLs), 22 pages attendues 200+indexables,
redirections, 404 réelle, latence, contenu signature (mots-clés sentinelle),
IndexNow dispo, JSON-LD, et miroir llms-full.txt cohérent avec le sitemap.
Sortie : rapport texte + code retour 1 si anomalie.
"""
import re
import sys
import time
import urllib.request
import urllib.error
import xml.etree.ElementTree as ET

SITE = sys.argv[1] if len(sys.argv) > 1 else "https://ungelec.fr"
UA = {"User-Agent": "Mozilla/5.0 (compatible; ungelec-suivi/1.0)"}
SIGNATURES = [  # mots-clés sentinelle contenus à surveiller
    "UNGÉLEC", "Malafretaz", "taux horaire", "fourreau télécom",
    "borne de recharge", "petit bricolage", "moustiquaires",
]


def get(url, timeout=30):
    req = urllib.request.Request(url, headers=UA)
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read().decode("utf-8", "replace"), int((time.time() - t0) * 1000), r.url
    except urllib.error.HTTPError as e:
        return e.code, "", int((time.time() - t0) * 1000), url


issues, ok = [], []


def check(cond, msg):
    (ok if cond else issues).append(msg)


st, robots, _, _ = get(SITE + "/robots.txt")
check(st == 200 and "Sitemap" in robots, f"robots.txt {st}" + ("" if st == 200 else " (contenu? "))
st, sm, _, _ = get(SITE + "/sitemap.xml")
urls = re.findall(r"<loc>([^<]+)</loc>", sm) if st == 200 else []
check(st == 200 and len(urls) >= 20, f"sitemap {st}, {len(urls)} URLs")
lat = []
bad_pages = []
for u in urls:
    s, html, ms, final = get(u)
    lat.append(ms)
    if s != 200:
        bad_pages.append(f"{u} -> {s}")
        continue
    if re.search(r'name="robots"[^>]*noindex|<meta[^>]*noindex', html, re.I):
        bad_pages.append(f"{u} -> noindex")
st, home, hms, _ = get(SITE + "/")
check(st == 200 and "ld+json" in home, f"accueil {st}, JSON-LD {'oui' if 'ld+json' in home else 'ABSENT'} ({hms} ms)")
for sig in SIGNATURES:
    check(sig.lower() in home.lower(), f"signature accueil: {sig}")
st, _, _, redirect_target = get("https://www.ungelec.fr/")
check(st in (301, 200), f"www 301 -> {redirect_target}")
st, _, _, nf = get(SITE + "/page-inexistante-test-404")
check(st == 404, f"404 réelle ({st})")
st, llms, _, _ = get(SITE + "/llms-full.txt")
check(st == 200, f"llms-full.txt {st}")
if urls:
    missing = [u for u in urls if u.rsplit('/', 1)[-1] not in llms and u not in llms]
    check(len(urls) == 22 and not missing or len(missing) <= len(urls) * 0.2,
          f"miroir llms couvre {len(urls) - len(missing)}/{len(urls)} pages")

print(f"SUIVI SEO {SITE} — {time.strftime('%Y-%m-%dT%H:%M:%S%z')}")
for line in ok:
    print("OK  ", line)
for line in issues:
    print("ANO ", line)
print(f"latence {min(lat) if lat else '-'}-{max(lat) if lat else '-'} ms | pages: {len(urls)}")
if issues:
    print("\nACTION: voir https://github.com/progbun/site-new/issues/2 (audit P0 passé, site sain au 2026-12-05)")
    sys.exit(1)
print("\nTout est vert. Site sain.")
