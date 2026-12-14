"""Recette du validateur serveur : 20 demandes valides, 20 invalides.

Aucun acces reseau, aucune ecriture en base : la recette tourne hors production.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))

from validate_lead import LeadRejected, validate_lead  # noqa: E402

VALID = [
    {"telephone": "06 12 34 56 78", "besoin": "Remplacement tableau", "commune": "Lyon"},
    {"telephone": "+33 6 12 34 56 78", "besoin": "Borne VE", "commune": "Villeurbanne"},
    {"telephone": "0478123456", "besoin": "Depannage", "commune": "Bron"},
    {"telephone": "06.12.34.56.78", "besoin": "Mise aux normes", "commune": "Vénissieux"},
    {"telephone": "06-12-34-56-78", "besoin": "Tableau + differentiel", "commune": "Caluire"},
    {"telephone": "0612345678", "besoin": "Eclairage LED", "commune": "Ecully"},
    {"telephone": "04 78 12 34 56", "besoin": "Prise renforcee", "commune": "Tassin"},
    {"telephone": "+33612345678", "besoin": "Interphone", "commune": "Oullins"},
    {"telephone": "06/12/34/56/78", "besoin": "Chauffe-eau", "commune": "Sainte-Foy"},
    {"telephone": "(06) 12 34 56 78", "besoin": "VMC", "commune": "Champagne"},
    {
        "telephone": "0612345678",
        "besoin": "Devis photovoltaique 6 kWc",
        "commune": "Lyon 3e",
        "prenom": "Marie",
        "email": "marie.dupont@example.fr",
        "prestation": "PV",
        "materiel": "Toiture",
        "creneau": "matin",
        "page": "/",
        "referer": "https://www.ungelec.fr/",
        "user_agent": "Mozilla/5.0",
    },
    {"telephone": "+33 4 78 12 34 56", "besoin": "Tableau", "commune": "Lyon", "prenom": "Ali"},
    {"telephone": "0612345678", "besoin": "Devis", "commune": "Lyon", "email": "a@b.co"},
    {"telephone": "06 12 34 56 78", "besoin": "Charge VE", "commune": "Meyzieu"},
    {"telephone": "0612345678", "besoin": "Diagnostic", "commune": "Décines"},
    {"telephone": "0612345678", "besoin": "Rénovation", "commune": "Rillieux"},
    {"telephone": "0612345678", "besoin": "Climatisation", "commune": "Corbas"},
    {"telephone": "0612345678", "besoin": "Ballon thermodynamique", "commune": "Mions"},
    {"telephone": "0612345678", "besoin": "Extension", "commune": "Jonage"},
    {"telephone": " 06 12 34 56 78 ", "besoin": "  Tableau  ", "commune": "  Lyon  "},
]

INVALID = [
    ({}, "missing"),
    ({"besoin": "x", "commune": "Lyon"}, "missing:telephone"),
    ({"telephone": "0612345678", "commune": "Lyon"}, "missing:besoin"),
    ({"telephone": "0612345678", "besoin": "x"}, "missing:commune"),
    ({"telephone": "   ", "besoin": "x", "commune": "Lyon"}, "missing:telephone"),
    ({"telephone": "0612345678", "besoin": "   ", "commune": "Lyon"}, "missing:besoin"),
    ({"telephone": "0612345678", "besoin": "x", "commune": "  "}, "missing:commune"),
    ({"telephone": "abcde", "besoin": "x", "commune": "Lyon"}, "bad_phone"),
    ({"telephone": "12345", "besoin": "x", "commune": "Lyon"}, "bad_phone"),
    ({"telephone": "0612345678" * 5, "besoin": "x", "commune": "Lyon"}, "too_long:telephone"),
    ({"telephone": "0612345678", "besoin": "x", "commune": "Lyon", "email": "pas-un-mail"}, "bad_email"),
    ({"telephone": "0612345678", "besoin": "x", "commune": "Lyon", "email": "a@b"}, "bad_email"),
    ({"telephone": "0612345678", "besoin": "x" * 5001, "commune": "Lyon"}, "too_long:besoin"),
    ({"telephone": "0612345678", "besoin": "x", "commune": "c" * 201}, "too_long:commune"),
    ({"telephone": "0612345678", "besoin": "x", "commune": "Lyon", "prenom": "p" * 121}, "too_long:prenom"),
    ({"telephone": "0612345678", "besoin": "x", "commune": "Lyon", "page": "p" * 301}, "too_long:page"),
    ({"telephone": "0612345678", "besoin": "x", "commune": "Lyon", "site_web": "http://spam"}, "honeypot"),
    ({"telephone": "0612345678", "besoin": "x", "commune": "Lyon", "prenom": ["liste"]}, "bad_type"),
    ("pas un dict", "not_a_dict"),
    (None, "not_a_dict"),
]


class TestValid(unittest.TestCase):
    def test_twenty_valid_accepted(self):
        self.assertEqual(len(VALID), 20)
        for i, payload in enumerate(VALID):
            with self.subTest(case=i):
                clean = validate_lead(payload)
                self.assertTrue(clean["telephone"])
                self.assertTrue(clean["besoin"])
                self.assertTrue(clean["commune"])


class TestInvalid(unittest.TestCase):
    def test_twenty_invalid_refused(self):
        self.assertEqual(len(INVALID), 20)
        for i, (payload, reason) in enumerate(INVALID):
            with self.subTest(case=i):
                with self.assertRaises(LeadRejected) as ctx:
                    validate_lead(payload)
                self.assertTrue(
                    ctx.exception.reason.startswith(reason.split(":")[0]),
                    "attendu %s, obtenu %s" % (reason, ctx.exception.reason),
                )


class TestNoLeak(unittest.TestCase):
    def test_reason_never_contains_value(self):
        secret = "tres-secret-" + "z" * 200
        with self.assertRaises(LeadRejected) as ctx:
            validate_lead({"telephone": secret, "besoin": "x", "commune": "Lyon"})
        self.assertNotIn(secret, str(ctx.exception))


if __name__ == "__main__":
    unittest.main(verbosity=2)
