"""Non-regression S02/S07 : coherence du JSON-LD sur les pages publiques.

Controle le bloc #business (https://ungelec.fr/#business) : identique partout,
adresse deja publique, geo recale sur l'adresse BAN, areaServed limite aux
communes reelles, aucun aggregateRating, telephone jamais masque, JSON-LD
minimal sur /carte/, prix de tarifs.html inchanges.

Aucun reseau, aucune ecriture : lecture statique des fichiers du depot.
Lancement : python -m unittest tests.test_jsonld -v
"""

import json
import math
import os
import re
import subprocess
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from jsonld_business import BUSINESS_ID, business  # noqa: E402
from villes_data import VILLES  # noqa: E402

BLOC_RE = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)

HTML = sorted(
    [f for f in os.listdir(ROOT) if f.endswith(".html")]
    + [os.path.join("carte", "index.html")]
)

ANCIEN_GEO = (46.3247, 5.1475)          # centre de Malafretaz, avant recentrage
GEO_INSEE = (46.328221, 5.143331)       # siege INSEE / OSM (hors housenumber)
PRIX_ATTENDUS = ["95.00", "55.00", "110.00", "70.00", "50.00", "135.00", "95.00"]


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as handle:
        return handle.read()


def blocs(rel):
    return [json.loads(corps) for corps in BLOC_RE.findall(read(rel))]


def noeuds(bloc):
    if isinstance(bloc, dict) and isinstance(bloc.get("@graph"), list):
        return [n for n in bloc["@graph"] if isinstance(n, dict)]
    return [bloc] if isinstance(bloc, dict) else []


def business_de(rel):
    for bloc in blocs(rel):
        for noeud in noeuds(bloc):
            if noeud.get("@id") == BUSINESS_ID:
                return noeud
    return None


def haversine(a, b):
    lat1, lon1, lat2, lon2 = map(math.radians, (*a, *b))
    h = (math.sin((lat2 - lat1) / 2) ** 2
         + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2)
    return 2 * 6371.0 * math.asin(math.sqrt(h))


class TestJsonLdValide(unittest.TestCase):
    def test_tous_les_blocs_json_valides(self):
        for rel in HTML:
            contenu = read(rel)
            for i, corps in enumerate(BLOC_RE.findall(contenu), 1):
                with self.subTest(page=rel, bloc=i):
                    json.loads(corps)

    def test_bloc_unique_par_page(self):
        for rel in HTML:
            self.assertLessEqual(len(blocs(rel)), 2, rel)

    def test_carte_porte_un_jsonld(self):
        contenu = blocs(os.path.join("carte", "index.html"))
        self.assertEqual(len(contenu), 1)
        types = [n.get("@type") for n in noeuds(contenu[0])]
        self.assertIn(["Electrician", "HomeAndConstructionBusiness", "LocalBusiness"], types)
        self.assertIn("WebPage", types)
        ent = business_de(os.path.join("carte", "index.html"))
        self.assertIsNotNone(ent)

    def test_aucune_note_ni_avis(self):
        for rel in HTML:
            contenu = read(rel)
            for corps in BLOC_RE.findall(contenu):
                self.assertNotIn("aggregateRating", corps, rel)
                self.assertNotIn('"review"', corps, rel)


class TestBlocBusinessIdentique(unittest.TestCase):
    PAGES_ATTENDUES = 25  # 24 pages + /carte/ (5 pages Conseils ajoutees par S05) ; google774... et nfc.html n'ont pas d'entite

    def test_pages_porteuses(self):
        pages = [rel for rel in HTML if business_de(rel) is not None]
        self.assertEqual(len(pages), self.PAGES_ATTENDUES, pages)

    def test_bloc_identique_partout(self):
        attendu = business()
        for rel in HTML:
            ent = business_de(rel)
            if ent is None:
                continue
            for cle, valeur in attendu.items():
                with self.subTest(page=rel, champ=cle):
                    self.assertEqual(ent.get(cle), valeur, rel)

    def test_empreinte_canonique_Unique(self):
        empreintes = {
            json.dumps({k: business_de(rel).get(k) for k in business()}, ensure_ascii=False, sort_keys=True)
            for rel in HTML if business_de(rel) is not None
        }
        self.assertEqual(len(empreintes), 1)

    def test_extensions_conservees(self):
        # Le catalogue de prix de l'accueil et celui de tarifs.html restent distincts.
        index = business_de("index.html")
        tarifs = business_de("tarifs.html")
        self.assertEqual(len(index["hasOfferCatalog"]["itemListElement"]), 16)
        self.assertEqual(len(tarifs["hasOfferCatalog"]["itemListElement"]), 7)


class TestAdresseEtGeo(unittest.TestCase):
    def test_adresse_deja_publique(self):
        # La rue figure en clair dans le HTML visible (pied de page) de chaque page.
        for rel in HTML:
            if business_de(rel) is None or rel.startswith("carte"):
                continue
            self.assertIn("370 route du Costal", read(rel), rel)
        self.assertIn("370 route du Costal", read("mentions-legales.html"))

    def test_street_address_present(self):
        for rel in HTML:
            ent = business_de(rel)
            if ent is None:
                continue
            self.assertEqual(ent["address"]["streetAddress"], "370 route du Costal", rel)
            self.assertEqual(ent["address"]["postalCode"], "01340")
            self.assertEqual(ent["address"]["addressLocality"], "Malafretaz")

    def test_geo_recale_sur_adresse(self):
        geo = business()["geo"]
        point = (geo["latitude"], geo["longitude"])
        # Proche du siege INSEE (adresse reelle) et loin de l'ancien centre de commune.
        self.assertLess(haversine(point, GEO_INSEE), 0.05)
        self.assertGreater(haversine(point, ANCIEN_GEO), 0.4)

    def test_telephone_reel(self):
        for rel in HTML:
            ent = business_de(rel)
            if ent is None:
                continue
            tel = ent["telephone"]
            self.assertNotIn("*", tel, rel)
            self.assertRegex(tel, r"^\+33[1-9]\d{8}$", rel)
        self.assertEqual(business()["telephone"], "+33" + "681924029")


class TestAreaServed(unittest.TestCase):
    def test_communes_reelles_uniquement(self):
        attendues = ["Malafretaz"] + [v["ville"] for v in VILLES]
        for rel in HTML:
            ent = business_de(rel)
            if ent is None:
                continue
            noms = [c.get("name") for c in ent["areaServed"]]
            self.assertEqual(noms, attendues, rel)
            self.assertTrue(all(c.get("@type") == "City" for c in ent["areaServed"]))

    def test_une_seule_variante(self):
        variantes = {
            tuple(c.get("name") for c in business_de(rel)["areaServed"])
            for rel in HTML if business_de(rel) is not None
        }
        self.assertEqual(len(variantes), 1)


class TestChampsHarmonises(unittest.TestCase):
    def test_champs_presents_partout(self):
        attendus = ("legalName", "logo", "priceRange", "sameAs",
                    "identifier", "openingHoursSpecification", "image")
        for rel in HTML:
            ent = business_de(rel)
            if ent is None:
                continue
            for cle in attendus:
                self.assertTrue(ent.get(cle), f"{rel} : {cle} absent")

    def test_identifier_siren(self):
        self.assertEqual(business()["identifier"]["value"], "824533103")
        self.assertEqual(business()["identifier"]["name"], "SIREN")

    def test_same_as_identique(self):
        self.assertEqual(
            business()["sameAs"],
            [
                "https://g.page/r/CTxR1ZUKkInJEBQ",
                "https://www.facebook.com/people/Ung%C3%A9lec/61596509217699/",
            ],
        )

    def test_horaires_identiques(self):
        horaires = business()["openingHoursSpecification"]
        self.assertEqual(len(horaires), 2)
        self.assertEqual(
            horaires[0]["dayOfWeek"], ["Monday", "Tuesday", "Thursday", "Friday"])
        self.assertEqual((horaires[0]["opens"], horaires[0]["closes"]), ("08:00", "19:00"))
        self.assertEqual(horaires[1]["dayOfWeek"], ["Wednesday", "Saturday"])
        self.assertEqual((horaires[1]["opens"], horaires[1]["closes"]), ("08:00", "12:00"))


class TestPrixInchanges(unittest.TestCase):
    def test_prix_jsonld_tarifs(self):
        offres = business_de("tarifs.html")["hasOfferCatalog"]["itemListElement"]
        self.assertEqual([o.get("price") or o["priceSpecification"]["minPrice"] for o in offres], PRIX_ATTENDUS)
        self.assertNotIn("price", offres[2])

    def test_prix_jsonld_index(self):
        offres = business_de("index.html")["hasOfferCatalog"]["itemListElement"]
        prix = [o.get("price") or o["priceSpecification"]["minPrice"] for o in offres if "price" in o or "priceSpecification" in o]
        fourni = next(o for o in offres if o.get("priceSpecification", {}).get("minPrice") == "110.00")
        self.assertNotIn("price", fourni)
        self.assertEqual(prix, PRIX_ATTENDUS)


class TestGenerateur(unittest.TestCase):
    def test_gen_layout_check(self):
        res = subprocess.run(
            [sys.executable, os.path.join("scripts", "gen_layout.py"), "--check"],
            cwd=ROOT, capture_output=True, text=True,
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("jsonld #business: pages a corriger: 0", res.stdout)
        self.assertIn("/carte/: conforme", res.stdout)


class TestGeoIndexation(unittest.TestCase):
    """GEO/SEO : llms.txt couvre le sitemap, /carte/ porte ses balises OG."""

    def test_llms_txt_couvre_toutes_les_urls_du_sitemap(self):
        sitemap = read("sitemap.xml")
        llms = read("llms.txt")
        urls = re.findall(r"<loc>([^<]+)</loc>", sitemap)
        self.assertTrue(urls)
        manquantes = [u for u in urls if u not in llms]
        self.assertEqual(manquantes, [], "URLs du sitemap absentes de llms.txt")

    def test_carte_balises_og(self):
        head = read(os.path.join("carte", "index.html")).split("</head>")[0]
        for prop in ("og:type", "og:title", "og:description", "og:url", "og:image"):
            self.assertIn(f'property="{prop}"', head)


if __name__ == "__main__":
    unittest.main()
