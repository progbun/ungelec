# -*- coding: utf-8 -*-
"""Contrôles de cohérence tarifaire du site public (issue #100).

Vérifie que les pages publiées portent la grille validée le 18/12/2026 :
pose seule 95 EUR le 1er point puis 55 EUR par point supplémentaire, fourni-posé dès 110 EUR
sans dégressivité, minimum 95 EUR uniquement en petit bricolage, aucun minimum électrique, barème de déplacement inchangé,
mention TVA exacte, ni TTC ni taux de TVA, aucune affirmation que Mâcon entier est offert.

Lancer : python -m unittest discover -s tests -p "test_*.py" -v
"""
import html as _html
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import devis_moteur as dm  # noqa: E402

MENTION_TVA = "TVA non applicable — article 293 B du CGI"
PAGES_TARIFEES = [
    "index.html", "tarifs.html", "electricite.html", "depannage-electrique.html",
    "multiservices.html", "faq.html", "zone.html", "services.html",
    "assistance-informatique.html", "domotique.html", "eclairage.html",
    "fourreau-telecom.html", "interphone-visiophone.html", "recharge-electrique.html",
    "renovation-electrique.html", "tableau-electrique.html",
] + [p.name for p in sorted((ROOT).glob("electricien-*.html"))]


def lire(nom):
    return (ROOT / nom).read_text(encoding="utf-8")


def texte(nom):
    t = lire(nom)
    t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", t, flags=re.S)
    t = _html.unescape(re.sub(r"<[^>]+>", " ", t))
    return re.sub(r"\s+", " ", t).replace("\u00a0", " ")


def jsonld(nom):
    blocs = re.findall(r'<script type="application/ld\+json">(.*?)</script>', lire(nom), re.S)
    return [json.loads(b) for b in blocs]


class GrilleDansLesPages(unittest.TestCase):
    def test_pages_tarifees_existent(self):
        for nom in PAGES_TARIFEES:
            with self.subTest(page=nom):
                self.assertTrue((ROOT / nom).exists(), f"{nom} manquant")

    def test_mention_tva_exacte_sur_les_pages_tarifees(self):
        for nom in PAGES_TARIFEES:
            with self.subTest(page=nom):
                self.assertIn(MENTION_TVA, texte(nom), f"mention TVA absente de {nom}")

    def test_aucun_ttc_ni_taux_de_tva_affiche(self):
        for nom in PAGES_TARIFEES + ["llms.txt", "llms-full.txt", "mentions-legales.html"]:
            with self.subTest(page=nom):
                t = texte(nom) if nom.endswith(".html") else lire(nom)
                self.assertNotRegex(t, r"(?i)\bTTC\b", f"TTC affiché dans {nom}")
                self.assertNotRegex(t, r"(?i)\bTVA\s*(?:à\s*)?(?:20|10|5[.,]5)\s*%", f"taux de TVA affiché dans {nom}")

    def test_pose_seule_multi_points_annoncee(self):
        attendus = {
            "index.html": ["95 € le premier point", "55 € par point standard supplémentaire"],
            "tarifs.html": ["95 €", "55 € / point", "même visite et même adresse"],
            "electricite.html": ["95 € pour le premier point", "55 € par point standard supplémentaire"],
            "depannage-electrique.html": ["95 € pour le premier point", "55 € par point standard supplémentaire"],
            "services.html": ["pose seule 95 € le premier point", "55 €/point"],
            "faq.html": ["95 € pour le premier point", "55 € par point standard supplémentaire"],
            "llms.txt": ["95 € le premier point", "55 € par point standard supplémentaire"],
            "llms-full.txt": ["95 € pour le premier point", "55 € par point standard supplémentaire"],
        }
        for nom, fragments in attendus.items():
            for frag in fragments:
                with self.subTest(page=nom, fragment=frag):
                    self.assertIn(frag, texte(nom) if nom.endswith(".html") else lire(nom))

    def test_ancienne_formulation_par_point_supprimee(self):
        anciennes = [
            "95 € par point",
            "95 € / point",
            "95&nbsp;€ / point, pose seule",
            "95&#160;€ / point",
            "remplacement standard dès 95 € pose seule",
        ]
        for nom in PAGES_TARIFEES + ["llms.txt", "llms-full.txt"]:
            brut = lire(nom)
            for a in anciennes:
                with self.subTest(page=nom, ancienne=a):
                    self.assertNotIn(a, brut)

    def test_fourni_pose_sans_degressivite(self):
        t = texte("tarifs.html")
        self.assertIn("dès 110 € / point, sans dégressivité", t)
        self.assertIn("sans dégressivité", texte("index.html"))
        self.assertIn("sans dégressivité", texte("faq.html"))
        self.assertIn("sans dégressivité", lire("llms.txt"))

    def test_minimum_intervention_et_un_seul_deplacement(self):
        for nom in ("index.html", "tarifs.html", "faq.html", "zone.html", "llms.txt"):
            with self.subTest(page=nom):
                t = (texte(nom) if nom.endswith(".html") else lire(nom)).lower()
                self.assertIn("petit bricolage et multiservices", t)
                self.assertIn("pas de minimum", t)
                self.assertIn("un seul déplacement", t)
        for nom in ("electricite.html", "depannage-electrique.html", "services.html", *[p.name for p in ROOT.glob("electricien-*.html")]):
            with self.subTest(page=nom):
                self.assertIn("en électricité, il n’y a pas de minimum", texte(nom).lower())
        self.assertIn("minimum d’intervention est de 95 €", texte("multiservices.html").lower())
        self.assertIn("les tarifs unitaires inférieurs à 95 €", texte("tarifs.html").lower())

    def test_bareme_deplacement_inchange(self):
        t = texte("tarifs.html")
        for frag in ["30 km", "Offert", "25 €", "45 €", "Sur devis"]:
            self.assertIn(frag, t)
        self.assertIn("Plus de 30 km et jusqu’à 40 km", t)
        self.assertIn("Plus de 40 km et jusqu’à 50 km", t)
        self.assertIn("Au-delà de 50 km", t)

    def test_informatique_tarification_confirmee(self):
        for nom in ("index.html", "tarifs.html", "assistance-informatique.html", "services.html"):
            t = texte(nom).lower()
            self.assertRegex(t, r"50\s*€\s*/\s*h", nom)
            self.assertIn("sans minimum", t, nom)
            self.assertIn("95 €", t, nom)

    def test_irve_borne_nominale_conditionnelle(self):
        for nom in ("index.html", "tarifs.html", "recharge-electrique.html"):
            t = texte(nom).lower()
            self.assertIn("7,4 kw", t, nom)
            self.assertIn("3,7 kw", t, nom)
            self.assertIn("verrouill", t, nom)
            self.assertIn("réglementaire", t, nom)

    def test_panne_tranche_15_minutes(self):
        from commercial import PANNE_SUPPLEMENT
        for nom in ("tarifs.html", "index.html", "depannage-electrique.html",
                    "faq.html", "electricite.html", "services.html", "conseil-prix-electricien-ain.html",
                    *[p.name for p in ROOT.glob("electricien-*.html")]):
            with self.subTest(page=nom):
                self.assertIn(PANNE_SUPPLEMENT, texte(nom))
                self.assertNotRegex(texte(nom), r"(?:temps supplémentaire (?:est facturé )?au prorata|70\s*€\s*/h au prorata après accord|heure supplémentaire entamée)")

    def test_taux_horaires_inchanges(self):
        self.assertIn("70 € / h", texte("tarifs.html"))
        self.assertIn("50 € / h", texte("tarifs.html"))
        self.assertIn("70 € / h au prorata", texte("electricite.html"))
        self.assertIn("50 € / h au prorata", texte("multiservices.html"))


class MaconNePasSurvendreLaGratuite(unittest.TestCase):
    INTERDITS = [
        "y compris pour Bourg-en-Bresse et Mâcon",
        "y compris à Bourg-en-Bresse et à Mâcon",
        "Bourg-en-Bresse et Mâcon inclus",
        "Bourg-en-Bresse et Mâcon sont dans la zone offerte",
        "comme Bourg-en-Bresse et Mâcon",
        "donc pour Mâcon il n’y a pas de supplément",
    ]

    def test_aucune_affirmation_macon_entier_offert(self):
        fichiers = [p.name for p in ROOT.glob("*.html")] + ["llms.txt", "llms-full.txt",
                                                            "scripts/gen_tarifs.py",
                                                            "scripts/villes_data.py",
                                                            "scripts/gen_villes.py",
                                                            "scripts/seo_home_patch.py"]
        for nom in fichiers:
            brut = lire(nom).replace("\\u2019", "’")
            for interdit in self.INTERDITS:
                with self.subTest(fichier=nom, interdit=interdit):
                    self.assertNotIn(interdit, brut)

    def test_gratuite_conditionnee_a_l_adresse_reelle(self):
        t = texte("tarifs.html")
        self.assertIn("Mâcon, la gratuité dépend de l’adresse réelle", t)
        self.assertIn("adresse réelle", texte("electricien-macon.html"))
        self.assertIn("adresse réelle", texte("zone.html"))


class GrilleIrve20261226(unittest.TestCase):
    """Grille IRVE validée le 26/12/2026 : prise renforcée fournie et posée
    dès 699 €, pose seule dès 650 €, borne fournie et posée sur devis.
    Restrictions : 3,7 kW max, câble 5 m compris, surplus sur devis,
    aucune offre >3,7 kW, aucune revendication de qualification IRVE détenue."""

    PAGES = ["index.html", "tarifs.html", "recharge-electrique.html", "llms-full.txt"]

    def test_montants_valides_partout(self):
        attendus = ["699", "650"]
        for nom in self.PAGES:
            t = texte(nom) if nom.endswith(".html") else lire(nom)
            t2 = t.replace("\u00a0", " ")
            for m in attendus:
                with self.subTest(page=nom, montant=m):
                    self.assertIn(m, t2, f"{m} absent de {nom}")

    def test_anciens_montants_absents(self):
        for nom in self.PAGES:
            t = texte(nom) if nom.endswith(".html") else lire(nom)
            t2 = t.replace("\u00a0", " ")
            with self.subTest(page=nom):
                for ancien in ["459", "519", "659", "600 €", "820 €", "1 590", "1 690", "810", "Easy Charge"]:
                    self.assertNotIn(ancien, t2, nom)

    def test_restrictions_affichees(self):
        for nom in ["tarifs.html", "recharge-electrique.html"]:
            t = texte(nom)
            with self.subTest(page=nom):
                self.assertIn("3,7", t)
                self.assertRegex(t, r"5\s?m")
                self.assertRegex(t, r"(?i)reprise du tableau")
                self.assertRegex(t, r"sur devis")

    def test_aucune_offre_superieure_a_37_kw(self):
        for nom in self.PAGES:
            t = texte(nom) if nom.endswith(".html") else lire(nom)
            with self.subTest(page=nom):
                self.assertNotRegex(t, r"(?:borne|offre)[^.]{0,80}(?:7,4 kW|11 kW|22 kW)[^.]{0,60}(?:à partir de|dès)", nom)

    def test_aucune_revendication_qualification_irve(self):
        for nom in self.PAGES:
            t = texte(nom) if nom.endswith(".html") else lire(nom)
            with self.subTest(page=nom):
                self.assertNotRegex(t, r"installateur qualifié IRVE moi")
                self.assertNotRegex(t, r"je suis qualifi(?:é|ée) IRVE", nom)


class DonneesStructurees(unittest.TestCase):
    def test_jsonld_valide_partout(self):
        for p in sorted(ROOT.glob("*.html")):
            with self.subTest(page=p.name):
                jsonld(p.name)  # lève si invalide

    def test_index_offres_prix_valides(self):
        offres = []
        for bloc in jsonld("index.html"):
            for noeud in bloc.get("@graph", [bloc]):
                cat = noeud.get("hasOfferCatalog") if isinstance(noeud, dict) else None
                if cat:
                    offres.extend(cat["itemListElement"])
        prix = {o.get("price") for o in offres if o.get("price")}
        for attendu in ("95.00", "55.00", "110.00", "70.00", "50.00", "135.00"):
            with self.subTest(prix=attendu):
                self.assertIn(attendu, prix)
        self.assertTrue(all(o.get("priceCurrency") == "EUR" for o in offres if o.get("price")))

    def test_tarifs_jsonld_offres_et_faq(self):
        noeuds, faq = [], []
        for bloc in jsonld("tarifs.html"):
            for n in bloc.get("@graph", [bloc]):
                noeuds.append(n)
                if n.get("@type") == "FAQPage":
                    faq = [q["name"] for q in n["mainEntity"]]
        offres = [o for n in noeuds if n.get("hasOfferCatalog")
                  for o in n["hasOfferCatalog"]["itemListElement"]]
        prix = {o.get("price") for o in offres}
        self.assertTrue({"95.00", "55.00", "110.00", "70.00", "50.00", "135.00"}.issubset(prix))
        self.assertTrue(any("plusieurs prises" in q.lower() for q in faq))
        self.assertTrue(any("nets de tva" in q.lower() for q in faq))
        self.assertTrue(any("déplacement" in q.lower() for q in faq))

    def test_faq_jsonld_correspond_aux_questions_visibles(self):
        blocs = jsonld("faq.html")
        questions_json = []
        for bloc in blocs:
            for n in bloc.get("@graph", [bloc]):
                if n.get("@type") == "FAQPage":
                    questions_json = [q["name"] for q in n["mainEntity"]]
        visibles = [m.strip() for m in re.findall(r"<summary><strong>(.*?)</strong></summary>", lire("faq.html"))]
        self.assertEqual(len(questions_json), len(visibles))
        for q in questions_json:
            with self.subTest(question=q):
                self.assertIn(q, visibles)

    def test_localbusiness_tarifs_prix_et_mention(self):
        brut = lire("tarifs.html")
        self.assertIn(MENTION_TVA, brut)
        self.assertIn('"priceCurrency": "EUR"', brut)

    def test_zone_jsonld_sans_prix_invente(self):
        for bloc in jsonld("zone.html"):
            self.assertNotIn("price", json.dumps(bloc))


class CoherenceAvecLeMoteur(unittest.TestCase):
    """Les exemples publiés doivent sortir du moteur, sans recopie manuelle."""

    def _total(self, visites):
        return dm.calculer({"visites": visites})["prix_net_total"]

    def test_exemples_tarifs_conformes_au_moteur(self):
        t = texte("tarifs.html")
        self.assertIn("1 point 95 €, 2 points 150 €, 3 points 205 €, 5 points 315 €", t)
        for n, attendu in ((1, 95), (2, 150), (3, 205), (5, 315)):
            with self.subTest(points=n):
                self.assertEqual(self._total([
                    {"distance_km": 30, "prestations": [{"type": "pose_seule", "quantite": n}]}]), attendu)

    def test_grille_publiee_egale_grille_du_moteur(self):
        self.assertEqual(dm.MINIMUM_INTERVENTION, dm.Decimal("95.00"))
        self.assertEqual(dm.BAREME["pose_seule"][1], dm.Decimal("95.00"))
        self.assertEqual(dm.POINT_SUPPLEMENTAIRE, dm.Decimal("55.00"))
        self.assertEqual(dm.BAREME["fourni_posee_standard"][1], dm.Decimal("110.00"))
        self.assertEqual(dm.BAREME["electricite"][1], dm.Decimal("70.00"))
        self.assertEqual(dm.BAREME["bricolage"][1], dm.Decimal("50.00"))
        self.assertEqual(dm.BAREME["panne"][1], dm.Decimal("135.00"))
        self.assertEqual(dm.DEPLACEMENT, [(dm.Decimal("30"), dm.Decimal("0")),
                                          (dm.Decimal("40"), dm.Decimal("25")),
                                          (dm.Decimal("50"), dm.Decimal("45"))])
        self.assertEqual(dm.MENTION_TVA, MENTION_TVA)


class MaconJamaisDeclareInclusSansNuance(unittest.TestCase):
    """Aucune page publique ne doit affirmer Mâcon inclus dans la zone gratuite sans nuance.

    Le centre de Mâcon est à environ 27 km de Malafretaz : la gratuité dépend de l'adresse
    réelle. Une phrase qui nomme Mâcon et une gratuité (inclus, compris, offert, gratuit,
    sans supplément, zone offerte) doit donc porter une nuance (« adresse », « dépend »,
    « page Zone ») ou être une question. Adapté aux formulations réellement publiées.
    """

    NUANCES = ("adresse", "dépend", "depend", "page zone")
    MOTS_GRATUITE = ("inclus", "incluse", "compris", "comprise", "offert", "offerte",
                     "gratuit", "gratuite", "sans supplément", "zone offerte")

    @staticmethod
    def _phrases(t):
        """Découpe un texte en phrases en conservant la ponctuation finale."""
        t = " ".join(t.splitlines())
        for ponct in ('?"', '?":', '? :', '?,'):
            t = t.replace(ponct, "? ")
        parts = re.split(r"([.!?;:]) ", t)
        out = []
        for i in range(0, len(parts), 2):
            p = parts[i].strip()
            if i + 1 < len(parts):
                p += parts[i + 1]
            if p:
                out.append(p)
        return out

    def test_aucune_phrase_affirme_macon_inclus_sans_nuance(self):
        fichiers = [p.name for p in sorted(ROOT.glob("*.html"))] + [
            "llms.txt", "llms-full.txt",
            "scripts/gen_tarifs.py", "scripts/villes_data.py",
            "scripts/gen_villes.py", "scripts/seo_home_patch.py",
        ]
        for nom in fichiers:
            brut = lire(nom).replace("\\u2019", "’")
            t = texte(nom) if nom.endswith(".html") else brut
            # Fichiers texte (llms.txt, scripts) : une phrase = une ligne, pas une
            # liste markdown entiere collee en un seul bloc par _phrases().
            phrases = self._phrases(t) if nom.endswith(".html") else [
                l for l in t.splitlines() if l.strip()
            ]
            for phrase in phrases:
                bas = phrase.lower()
                if ("mâcon" not in bas and "macon" not in bas):
                    continue
                if not any(m in bas for m in self.MOTS_GRATUITE):
                    continue
                with self.subTest(fichier=nom, phrase=phrase[:140]):
                    # Une question (meme suivie de "," ou d'un guillemet en fin de ligne JS) est nuancee.
                    fin = phrase.rstrip(' \t\r\n"\'»,;:.')
                    nuance = any(n in bas for n in self.NUANCES) or fin.endswith("?")
                    self.assertTrue(nuance, f"{nom} affirme Mâcon inclus sans nuance : {phrase!r}")

    def test_tarifs_et_faq_renvoient_a_la_page_zone(self):
        self.assertIn("zone détaillée sur la page Zone", texte("tarifs.html"))
        self.assertIn("zone détaillée sur la page Zone", texte("faq.html"))
        self.assertIn("déplacement gratuit dépend de l’adresse réelle", texte("faq.html"))


class PointMetierOuvertForfaitsSousLeMinimum(unittest.TestCase):
    """POINT MÉTIER OUVERT — non tranché ici, aucun montant modifié ni inventé.

    La grille validée du 18/12/2026 pose un minimum d'intervention de 95 €, déplacement
    inclus. Or « tarifs.html » (table « Petit bricolage ») et « index.html » affichent
    encore des forfaits « dès X € » inférieurs à 95 €. Ces montants sont PRÉ-EXISTANTS
    (présents sur main avant la PR #101) : la PR ne les a ni ajoutés ni modifiés, et ils
    ne doivent pas être changés sans décision métier.

    Question posée à l'utilisateur dans l'issue #100 :
        le minimum universel de 95 € (déplacement inclus) s'applique-t-il aussi aux
        forfaits bricolage « dès 45 € » à « dès 90 € » ?

    Ce test est un garde-mémoire documentaire (il passe aujourd'hui). Il n'énonce aucune
    règle commerciale : il liste les montants concernés et échoue si l'un d'eux change
    sans que cette liste et la question ouverte soient mises à jour.
    """

    MONTANTS_TARIFS = [
        ("Montage de mobilier en kit", "dès 60 € par meuble"),
        ("Suspension de TV sur support fourni", "dès 90 €, jusqu’à 1 h 30"),
        ("Fixation de miroir ou de tableau", "dès 55 €"),
        ("Réfection de joint de silicone (douche, cuisine)", "dès 90 € par zone"),
        ("Réglage de porte coulissante", "dès 75 €"),
        ("Pose de moustiquaire", "dès 45 € par fenêtre (hors fournitures)"),
        ("Débouchage de siphon ou d’évier", "dès 89 €"),
        ("Installation d’électroménager (four, micro-ondes encastrable, hotte)", "dès 90 €"),
    ]
    MONTANTS_ACCUEIL = [
        "montage de meuble dès 60 €",
        "suspension de TV dès 90 €",
        "miroir ou tableau dès 55 €",
        "dès 90 € par zone",
        "débouchage de siphon dès 89 €",
        "électroménager encastrable dès 90 €",
        "moustiquaire dès 45 €",
    ]

    def test_forfaits_bricolage_preexistants_sous_le_minimum_95(self):
        t = texte("tarifs.html")
        for libelle, montant in self.MONTANTS_TARIFS:
            with self.subTest(libelle=libelle):
                self.assertIn(f"{libelle} {montant}", t)
        ti = texte("index.html")
        for frag in self.MONTANTS_ACCUEIL:
            with self.subTest(fragment=frag):
                self.assertIn(frag, ti)
        # Aucun de ces montants n'est un montant validé de la grille : ils restent
        # inférieurs au minimum de 95 € tant que la question métier n'est pas tranchée.
        self.assertTrue(all(montant.startswith("dès ") for _, montant in self.MONTANTS_TARIFS))


class IdempotenceDesGenerateurs(unittest.TestCase):
    """Rejouer un générateur sur une copie hors dépôt ne doit produire aucun écart.

    Attendu : sortie identique au fichier versionné (git diff vide). Régression
    historique : scripts/gen_tarifs.py supprimait aria-current="page" sur le lien
    de navigation « Tarifs » à chaque régénération.
    """

    def _rejouer(self, script, cible):
        import shutil
        import subprocess
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            shutil.copytree(ROOT / "scripts", tmp / "scripts",
                            ignore=shutil.ignore_patterns("__pycache__"))
            for page in ROOT.glob("*.html"):
                shutil.copy2(page, tmp / page.name)
            r = subprocess.run([sys.executable, str(tmp / "scripts" / script)],
                               cwd=str(tmp), capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, f"{script} a échoué : {r.stderr}")
            produit = (tmp / cible).read_text(encoding="utf-8")

        attendu = (ROOT / cible).read_text(encoding="utf-8")
        self.assertEqual(attendu, produit,
                         f"{script} n'est pas idempotent sur {cible} : le rejouer modifie le fichier")

    def test_gen_tarifs_idempotent(self):
        self._rejouer("gen_tarifs.py", "tarifs.html")

    def test_gen_llms_idempotent(self):
        self._rejouer("gen_llms.py", "llms-full.txt")

    def test_gen_tarifs_preserve_aria_current(self):
        self.assertIn('<a href="/#tarifs" aria-current="page">Tarifs</a>', lire("tarifs.html"))
        self.assertRegex(lire("tarifs.html"), r'aria-current="page">Tarifs</a>')


if __name__ == "__main__":
    unittest.main(verbosity=2)
