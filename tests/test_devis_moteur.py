# -*- coding: utf-8 -*-
"""Recette de la grille tarifaire validée le 18/12/2026 (issue #100).

Lancer : python -m unittest discover -s tests -p "test_*.py" -v
"""
import sys
import unittest
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import devis_moteur as dm  # noqa: E402


def devis(visites):
    return dm.calculer({"visites": visites})


def total(visites):
    return devis(visites)["prix_net_total"]


def visite(distance, *prestations):
    return {"distance_km": distance, "prestations": list(prestations)}


class RecettePoseSeule(unittest.TestCase):
    """Pose seule : 1er point 95 EUR, chaque point supplémentaire 55 EUR, même visite, même adresse."""

    def test_quantites_a_30_km(self):
        attendus = {1: 95, 2: 150, 3: 205, 4: 260, 5: 315, 10: 590}
        for n, attendu in attendus.items():
            with self.subTest(points=n):
                d = devis([visite(10, {"type": "pose_seule", "quantite": n})])
                self.assertEqual(d["prix_net_total"], attendu)
                self.assertFalse(d["prix_net_total_partiel"])

    def test_deux_points_a_35_ou_40_km(self):
        for km in (35, 40):
            with self.subTest(km=km):
                self.assertEqual(
                    total([visite(km, {"type": "pose_seule", "quantite": 2})]), 175)

    def test_deux_points_a_40_01_ou_50_km(self):
        for km in (40.01, 50):
            with self.subTest(km=km):
                self.assertEqual(
                    total([visite(km, {"type": "pose_seule", "quantite": 2})]), 195)

    def test_deux_points_a_50_01_km_sur_devis_sans_total_invente(self):
        d = devis([visite(50.01, {"type": "pose_seule", "quantite": 2})])
        self.assertTrue(d["prix_net_total_partiel"])
        dep = [l for l in d["lignes"] if l["type"] == "deplacement"][0]
        self.assertIsNone(dep["montant_net"])
        self.assertIsNone(dep["prix_unitaire_net"])
        # Seules les prestations chiffrées sont totalisées : 95 + 55 = 150, aucun montant de déplacement.
        self.assertEqual(d["prix_net_total"], 150)
        self.assertTrue(any("au-delà de 50 km" in m for m in d["mentions_a_confirmer"]))

    def test_deux_visites_distinctes_un_point_chacune(self):
        self.assertEqual(total([
            visite(12, {"type": "pose_seule", "quantite": 1}),
            visite(28, {"type": "pose_seule", "quantite": 1}),
        ]), 190)

    def test_pose_seule_a_40_km(self):
        self.assertEqual(total([visite(40, {"type": "pose_seule", "quantite": 1})]), 120)

    def test_pas_de_double_facturation_ni_de_minimum_en_double(self):
        d = devis([visite(30, {"type": "pose_seule", "quantite": 2})])
        self.assertEqual(d["prix_net_total"], 150)
        self.assertEqual(len([l for l in d["lignes"] if l["type"] == "deplacement"]), 1)
        self.assertFalse([l for l in d["lignes"] if l["type"] == "minimum_intervention"])
        self.assertFalse([l for l in d["lignes"] if l["type"] == "deplacement"
                          and l["montant_net"] not in (0.0,)])

    def test_points_repartis_sur_plusieurs_lignes_meme_visite(self):
        # 1 + 2 points dans la même visite : 95 + 55 + 55 = 205 (pas 95 + 95 + 55).
        self.assertEqual(total([visite(10, {"type": "pose_seule", "quantite": 1},
                                       {"type": "pose_seule", "quantite": 2})]), 205)


class RecetteHorairesEtPanne(unittest.TestCase):
    def test_bricolage_1h_a_35_km(self):
        self.assertEqual(total([visite(35, {"type": "bricolage", "duree_h": 1})]), 95)

    def test_panne_2h30_a_10_km(self):
        d = dm.calculer({"visites": [visite(10, {
            "type": "panne", "quantite": 1, "duree_h": 2.5, "accord_heure_sup": True})]})
        self.assertEqual(d["prix_net_total"], 170)
        self.assertFalse(d["prix_net_total_partiel"])

    def test_informatique_domicile_minimum_et_deplacement(self):
        for km in (10, 35, 45):
            self.assertEqual(total([visite(km, {"type": "informatique_domicile", "duree_h": 1})]), 95)
        self.assertEqual(total([visite(35, {"type": "informatique_domicile", "duree_h": 2})]), 125)

    def test_informatique_distance_sans_minimum_ni_deplacement(self):
        d = devis([{"prestations": [{"type": "informatique_distance", "duree_h": 0.5}]}])
        self.assertEqual(d["prix_net_total"], 25)
        self.assertFalse([l for l in d["lignes"] if l["type"] in ("deplacement", "minimum_intervention")])

    def test_panne_jusqua_2h_plus_pose_a_35_km(self):
        self.assertEqual(total([visite(35,
            {"type": "panne", "quantite": 1, "duree_h": 2},
            {"type": "pose_seule", "quantite": 1})]), 255)

    def test_electricite_1h30_a_10_km(self):
        self.assertEqual(total([visite(10, {"type": "electricite", "duree_h": 1.5})]), 105)

    def test_prorata_sans_arrondi_a_lheure_superieure(self):
        # 1 h 45 à 70 EUR/h = 122,50 EUR (aucun arrondi à 2 h).
        self.assertEqual(total([visite(10, {"type": "electricite", "duree_h": 1.75})]), 122.5)
        self.assertEqual(total([visite(10, {"type": "bricolage", "duree_h": 3.2})]), 160)

    def test_prorata_electricite_sans_minimum(self):
        # 1 h 15 d’électricité = 87,50 EUR, sans minimum.
        d = devis([visite(10, {"type": "electricite", "duree_h": 1.25})])
        self.assertEqual(d["prix_net_total"], 87.5)
        compl = [l for l in d["lignes"] if l["type"] == "minimum_intervention"]
        self.assertEqual(len(compl), 0)

    def test_panne_tranches_15_minutes_entamees(self):
        for duree, attendu, tranches in [
            ("1.99", 135, 0), ("2", 135, 0), ("2.0001", 152.5, 1),
            ("2.01", 152.5, 1), ("2.25", 152.5, 1), ("2.2501", 170, 2),
            ("2.5", 170, 2), ("2.5001", 187.5, 3),
            ("2.75", 187.5, 3), ("2.7501", 205, 4), ("3", 205, 4),
            ("3.0001", 222.5, 5), ("4", 275, 8),
        ]:
            with self.subTest(duree=duree):
                d = devis([visite(10, {"type": "panne", "quantite": 1,
                    "duree_h": duree, "accord_heure_sup": True})])
                self.assertEqual(d["prix_net_total"], attendu)
                supplement = [l for l in d["lignes"] if l["type"] == "panne_heure_sup"]
                if tranches:
                    self.assertEqual(supplement[0]["quantite"], tranches)
                    self.assertEqual(supplement[0]["prix_unitaire_net"], 17.5)
                else:
                    self.assertFalse(supplement)

    def test_panne_au_dela_de_2h_sans_accord_reste_a_confirmer(self):
        d = dm.calculer({"visites": [visite(10, {
            "type": "panne", "quantite": 1, "duree_h": 2.5})]})
        self.assertTrue(d["prix_net_total_partiel"])
        self.assertEqual(d["prix_net_total"], 135)
        self.assertTrue(any("accord" in m for m in d["mentions_a_confirmer"]))

    def test_minimum_intervention_95_deplacement_inclus(self):
        # 1 h de bricolage à 10 km = 50 EUR -> complément 45 EUR pour atteindre 95 EUR.
        d = devis([visite(10, {"type": "bricolage", "duree_h": 1})])
        self.assertEqual(d["prix_net_total"], 95)
        compl = [l for l in d["lignes"] if l["type"] == "minimum_intervention"]
        self.assertEqual(len(compl), 1)
        self.assertEqual(compl[0]["montant_net"], 45.0)


class RecetteDeplacement(unittest.TestCase):
    def test_limites_exactes_et_immediatement_superieures(self):
        # (distance, déplacement attendu, statut)
        cas = [
            (0, 0, "offert"),
            (30, 0, "offert"),
            (30.01, 25, "facture"),
            (40, 25, "facture"),
            (40.01, 45, "facture"),
            (50, 45, "facture"),
        ]
        for km, attendu, statut in cas:
            with self.subTest(km=km):
                montant, st = dm.deplacement_du_km(km)
                self.assertEqual(st, statut)
                self.assertEqual(float(montant), attendu)
        for km in (50.01, 51, 120):
            with self.subTest(km=km):
                montant, st = dm.deplacement_du_km(km)
                self.assertIsNone(montant)
                self.assertEqual(st, "a_confirmer")

    def test_un_seul_deplacement_par_visite(self):
        d = devis([visite(45, {"type": "electricite", "duree_h": 2},
                          {"type": "pose_seule", "quantite": 2},
                          {"type": "bricolage", "duree_h": 1})])
        deps = [l for l in d["lignes"] if l["type"] == "deplacement"]
        self.assertEqual(len(deps), 1)
        self.assertEqual(deps[0]["montant_net"], 45.0)
        # 140 + 150 + 50 + 45 = 385, aucune dégressivité, un seul déplacement.
        self.assertEqual(d["prix_net_total"], 385)

    def test_deux_visites_deux_deplacements_distincts(self):
        d = devis([
            visite(45, {"type": "pose_seule", "quantite": 1}),
            visite(35, {"type": "pose_seule", "quantite": 1}),
        ])
        deps = [l for l in d["lignes"] if l["type"] == "deplacement"]
        self.assertEqual([x["montant_net"] for x in deps], [45.0, 25.0])
        self.assertEqual(d["prix_net_total"], 95 + 45 + 95 + 25)


class NonDegressiviteFourniPose(unittest.TestCase):
    def test_fourni_pose_unitaire_constant(self):
        for n, attendu in ((1, 110), (2, 220), (3, 330), (5, 550), (10, 1100)):
            with self.subTest(points=n):
                d = devis([visite(10, {"type": "fourni_posee_standard", "quantite": n})])
                self.assertEqual(d["prix_net_total"], attendu)
                self.assertFalse(d["prix_net_total_partiel"])

    def test_fourni_pose_jamais_inferieur_a_110_par_point(self):
        d = devis([visite(10, {"type": "fourni_posee_standard", "quantite": 4})])
        for l in d["lignes"]:
            if l["type"] == "fourni_posee_standard":
                self.assertEqual(l["prix_unitaire_net"], 110.0)

    def test_melange_pose_seule_et_fourni_pose(self):
        # 2 pose seule + 1 fourni-posé à 30 km : 95 + 55 + 110 = 260.
        self.assertEqual(total([visite(10,
            {"type": "pose_seule", "quantite": 2},
            {"type": "fourni_posee_standard", "quantite": 1})]), 260)


class CasNonStandardEtInvalides(unittest.TestCase):
    def test_prestations_hors_grille_jamais_chiffrees(self):
        for typ in ("creation_circuit", "modification_circuit", "reparation_imprevue",
                    "acces_complexe", "sur_devis"):
            with self.subTest(typ=typ):
                d = devis([visite(10, {"type": typ})])
                self.assertTrue(d["prix_net_total_partiel"])
                self.assertEqual(d["prix_net_total"], 0.0)  # aucun montant inventé
                self.assertTrue(d["mentions_a_confirmer"])

    def test_type_inconnu_bloque(self):
        with self.assertRaises(dm.BlocageDevis) as ctx:
            devis([visite(10, {"type": "forgeage", "quantite": 1})])
        self.assertEqual(ctx.exception.code, "prix_inconnu")

    def test_quantites_invalides(self):
        for qte in (0, -1, 1.5, "abc", None, True):
            with self.subTest(qte=qte):
                with self.assertRaises(dm.BlocageDevis):
                    devis([visite(10, {"type": "pose_seule", "quantite": qte})])

    def test_durees_invalides(self):
        for duree in (0, -2, None, "x", True):
            with self.subTest(duree=duree):
                with self.assertRaises(dm.BlocageDevis):
                    devis([visite(10, {"type": "electricite", "duree_h": duree})])

    def test_panne_quantite_unique(self):
        for qte in (2, 0.5, 0):
            with self.subTest(qte=qte):
                with self.assertRaises(dm.BlocageDevis) as ctx:
                    devis([visite(10, {"type": "panne", "quantite": qte})])
                self.assertIn(ctx.exception.code, ("panne_quantite", "quantite_invalide"))

    def test_distance_manquante_ou_negative(self):
        with self.assertRaises(dm.BlocageDevis) as ctx:
            dm.calculer({"visites": [{"prestations": [{"type": "pose_seule", "quantite": 1}]}]})
        self.assertEqual(ctx.exception.code, "distance_manquante")
        with self.assertRaises(dm.BlocageDevis) as ctx:
            devis([visite(-1, {"type": "pose_seule", "quantite": 1})])
        self.assertEqual(ctx.exception.code, "distance_negative")

    def test_prix_saisi_interdit(self):
        with self.assertRaises(dm.BlocageDevis) as ctx:
            devis([visite(10, {"type": "pose_seule", "quantite": 1, "prix": 12})])
        self.assertEqual(ctx.exception.code, "champ_prix_interdit")
        with self.assertRaises(dm.BlocageDevis):
            dm.calculer({"total": 10, "visites": []})

    def test_prestations_ou_visites_vides(self):
        for entree in ({"visites": []}, {"visites": [{"distance_km": 10, "prestations": []}]}, {}):
            with self.subTest(entree=entree):
                with self.assertRaises(dm.BlocageDevis):
                    dm.calculer(entree)


class MentionsEtDeterminisme(unittest.TestCase):
    def test_mention_tva_obligatoire_et_aucun_ttc(self):
        d = devis([visite(10, {"type": "pose_seule", "quantite": 1})])
        self.assertEqual(d["mention_tva"], "TVA non applicable — article 293 B du CGI")
        self.assertEqual(d["tva"], d["mention_tva"])
        texte = dm.rendre_texte(d).lower()
        self.assertNotIn("ttc", texte)
        self.assertNotIn("taux de tva", texte)
        self.assertNotIn("20 %", texte)
        self.assertIn("devis gratuit", texte)
        self.assertIsNone(d.get("total_ttc"))
        self.assertIsNone(d.get("tva_taux_pct"))

    def test_determinisme(self):
        entree = {"visites": [visite(42, {"type": "pose_seule", "quantite": 3})]}
        self.assertEqual(dm.calculer_json(entree), dm.calculer_json(entree))


class RechargeBorne16A(unittest.TestCase):
    """Grille recharge : prise renforcée 699 EUR, pose seule borne 16 A 650 EUR, 12 EUR/m au-delà de 5 m."""

    OK = {"maison_individuelle": True, "monophase": True, "puissance_nominale_kw": 3.7, "eligibilite_reglementaire_confirmee": True}

    def _devis(self, presta, date="2026-12-31"):
        return dm.calculer({"date": date, "visites": [visite(10, presta)]})

    def test_prise_renforcee_5m(self):
        d = self._devis({"type": "recharge_prise_renforcee", "longueur_m": 5, **self.OK})
        self.assertEqual(d["prix_net_total"], 699)
        self.assertFalse(d["prix_net_total_partiel"])

    def test_prise_renforcee_au_dela_de_5m_non_chiffree(self):
        d = self._devis({"type": "recharge_prise_renforcee", "longueur_m": 6, **self.OK})
        self.assertTrue(d["prix_net_total_partiel"])
        self.assertEqual(d["prix_net_total"], 0)

    def test_pose_seule_borne_12_euros_par_metre_au_dela_de_5m(self):
        for longueur, attendu in {5: 650, 6: 662, 9: 698, 10: 710}.items():
            with self.subTest(longueur=longueur):
                d = self._devis({"type": "recharge_pose_seule_borne", "longueur_m": longueur,
                                 "verrouillage_16a": "cle", "detection_6ma_dc": True, **self.OK})
                self.assertEqual(d["prix_net_total"], attendu)
                self.assertFalse(d["prix_net_total_partiel"])

    def test_borne_fournie_sur_devis_jamais_chiffree(self):
        d = self._devis({"type": "recharge_borne_fournie", "longueur_m": 5,
                         "verrouillage_16a": "outil", "differentiel_type_b": True, **self.OK})
        self.assertTrue(d["prix_net_total_partiel"])
        self.assertTrue(any("devis sur mesure" in m for m in d["mentions_a_confirmer"]))

    def test_hors_perimetre_triphase_bloque(self):
        with self.assertRaises(dm.BlocageDevis) as cm:
            self._devis({"type": "recharge_pose_seule_borne", "longueur_m": 5, "verrouillage_16a": "cle",
                         "detection_6ma_dc": True, "maison_individuelle": True, "monophase": False})
        self.assertEqual(cm.exception.code, "hors_perimetre_recharge")

    def test_verrouillage_16a_et_protection_dc_exiges(self):
        for champ in ("verrouillage_16a", "detection_6ma_dc"):
            base = {"type": "recharge_pose_seule_borne", "longueur_m": 5, "verrouillage_16a": "cle",
                    "detection_6ma_dc": True, **self.OK}
            base.pop(champ)
            with self.subTest(champ=champ):
                with self.assertRaises(dm.BlocageDevis):
                    self._devis(base)

    def test_borne_74_conditionnelle(self):
        base = {"type": "recharge_pose_seule_borne", "longueur_m": 5,
                "verrouillage_16a": "outil", "detection_6ma_dc": True, **self.OK,
                "puissance_nominale_kw": 7.4}
        with self.assertRaises(dm.BlocageDevis) as cm:
            self._devis(base)
        self.assertEqual(cm.exception.code, "bridage_a_confirmer")
        self.assertEqual(self._devis(dict(base, bridage_constructeur_documente=True))["prix_net_total"], 650)
        for kwargs in ({"puissance_nominale_kw": 11}, {"eligibilite_reglementaire_confirmee": False}):
            with self.assertRaises(dm.BlocageDevis):
                self._devis(dict(base, **kwargs))

    def test_longueur_absente_ou_fractionnaire_bloque(self):
        for valeur, code in ((None, "longueur_manquante"), (5.5, "longueur_invalide")):
            with self.subTest(valeur=valeur):
                with self.assertRaises(dm.BlocageDevis) as cm:
                    self._devis({"type": "recharge_prise_renforcee", "longueur_m": valeur, **self.OK})
                self.assertEqual(cm.exception.code, code)

    def test_iso_15118_20_requise_pour_un_devis_2027(self):
        presta = {"type": "recharge_borne_fournie", "longueur_m": 5, "verrouillage_16a": "cle",
                  "detection_6ma_dc": True, **self.OK}
        with self.assertRaises(dm.BlocageDevis) as cm:
            self._devis(presta, date="2027-01-02")
        self.assertEqual(cm.exception.code, "conformite_iso_a_prouver")
        d = self._devis(dict(presta, conformite_iso_15118_20=True), date="2027-01-02")
        self.assertTrue(d["prix_net_total_partiel"])
        # La veille, la même prestation passe sans justification.
        self.assertTrue(self._devis(presta, date="2026-12-31")["prix_net_total_partiel"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
