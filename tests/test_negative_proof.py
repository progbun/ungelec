"""Preuve NEGATIVE du durcissement du formulaire de devis UNGELEC.

Trois demandes doivent etre rejetees, et le rejet doit etre observable :
  1. devis entierement vide            -> missing:telephone
  2. devis valide mais honeypot rempli -> honeypot
  3. devis trop long                   -> too_long:<champ>

Plus trois verifications statiques sur le code livre :
  - le piege est present, invisible et hors tabulation (index.html) ;
  - le garde JS s'execute AVANT l'appel a window.ungelecLead (donc avant
    toute insertion Supabase et avant toute ouverture de la messagerie) ;
  - aucune cle de service (service_role / sb_secret) n'est en dur.

Aucun reseau, aucune base, aucune ecriture : tout tourne hors production.
Lancement : python -m unittest tests.test_negative_proof -v
"""

import os
import re
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))

from validate_lead import LeadRejected, validate_lead  # noqa: E402

INDEX = os.path.join(ROOT, "index.html")


def read(path):
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def rejection(payload):
    """Retourne (raison, payload propre) sans laisser fuiter la valeur."""
    try:
        return None, validate_lead(payload)
    except LeadRejected as exc:
        return exc.reason, None


class TestNegativeProof(unittest.TestCase):
    def test_01_empty_devis_is_rejected(self):
        reason, clean = rejection({})
        self.assertEqual(reason, "missing:telephone")
        self.assertIsNone(clean)

    def test_02_honeypot_filled_is_rejected(self):
        payload = {
            "site_web": "http://spam.example/viagra",
            "telephone": "0612345678",
            "besoin": "Remplacement du tableau electrique.",
            "commune": "Malafretaz",
            "email": "robot@spam.example",
        }
        reason, clean = rejection(payload)
        self.assertEqual(reason, "honeypot")
        self.assertIsNone(clean)

    def test_03_too_long_is_rejected(self):
        cases = [
            ({"telephone": "0612345678", "besoin": "x" * 5001, "commune": "Lyon"}, "too_long:besoin"),
            ({"telephone": "0612345678", "besoin": "x", "commune": "c" * 201}, "too_long:commune"),
            ({"telephone": "0" * 41, "besoin": "x", "commune": "Lyon"}, "too_long:telephone"),
        ]
        for payload, expected in cases:
            with self.subTest(field=expected):
                reason, clean = rejection(payload)
                self.assertEqual(reason, expected)
                self.assertIsNone(clean)


class TestHoneypotMarkup(unittest.TestCase):
    def setUp(self):
        self.html = read(INDEX)

    def test_honeypot_is_present_and_invisible(self):
        line = next(
            (l for l in self.html.splitlines() if 'name="site_web"' in l),
            None,
        )
        self.assertIsNotNone(line, 'champ piege name="site_web" absent')
        self.assertIn("aria-hidden=\"true\"", line)
        self.assertIn("left:-9999px", line)
        self.assertIn("tabindex=\"-1\"", line)
        self.assertIn("autocomplete=\"off\"", line)
        # Un humain ne peut ni le voir ni le tabuler : 1px, hors ecran, aria-hidden.
        self.assertIn("width:1px;height:1px", line)

    def test_js_guard_runs_before_supabase_call(self):
        # ENV-4 (2026-12-28) : le lead Supabase part UNIQUEMENT apres la
        # confirmation utilisateur ; la garde honeypot s'applique toujours AVANT.
        guard = self.html.find("data.get('site_web')")
        confirm = self.html.find("confirmSent.addEventListener")
        insert = self.html.find("preparedRequest.lead && window.ungelecLead")
        self.assertGreater(guard, 0, "garde honeypot absente du script")
        self.assertGreater(confirm, 0, "gestionnaire de confirmation absent")
        self.assertGreater(insert, 0, "appel Supabase differ� introuvable")
        # La garde honeypot est dans le gestionnaire submit ; l'insertion
        # differ�e est dans le gestionnaire confirm (d�clench� plus tard
        # obligatoirement : l'utilisateur confirme APRES la soumission).
        submit = self.html.find("form.addEventListener('submit'")
        self.assertGreater(submit, 0)
        self.assertIn("return;", self.html[guard:guard+400])
        zone_submit = self.html[self.html.find("form.addEventListener('submit'"):confirm]
        self.assertNotIn("window.ungelecLead(", zone_submit, "appel Supabase pendant la preparation")

    def test_client_constraints_declared(self):
        for needle in ('name="telephone"', 'maxlength="25"', 'pattern="', 'required'):
            self.assertIn(needle, self.html)


class TestNoServiceKey(unittest.TestCase):
    FORBIDDEN = re.compile(
        r"(service_role|sb_secret_|SUPABASE_SERVICE_ROLE|postgresql://[^\\s\"']+:[^\\s\"']+@)",
        re.IGNORECASE,
    )
    SKIP_DIRS = {".git", "node_modules", "__pycache__", "test-results", "playwright-report"}

    def test_no_service_key_in_repo(self):
        hits = []
        for dirpath, dirnames, filenames in os.walk(ROOT):
            dirnames[:] = [d for d in dirnames if d not in self.SKIP_DIRS]
            for name in filenames:
                if name == "test_negative_proof.py":  # ce fichier contient les motifs de recherche
                    continue
                if not name.endswith((".js", ".html", ".py", ".sql", ".json", ".yml", ".yaml", ".md")):
                    continue
                path = os.path.join(dirpath, name)
                try:
                    text = read(path)
                except (UnicodeDecodeError, OSError):
                    continue
                for lineno, line in enumerate(text.splitlines(), 1):
                    if self.FORBIDDEN.search(line):
                        hits.append("%s:%d" % (os.path.relpath(path, ROOT), lineno))
        self.assertEqual(hits, [], "cle de service en dur : %s" % hits)


class TestClientVsSqlAlignment(unittest.TestCase):
    """Le validateur et le JS doivent rester dans les bornes SQL.

    sql/20261214_demandes_devis_hardening.sql impose des bornes plus strictes
    que supabase-leads.js / tools/validate_lead.py. Un payload accepte cote
    client peut donc etre refuse par PostgreSQL (23514), et l'erreur est
    avalee par .catch() cote navigateur : la demande est perdue en silence.
    Ce test fige la liste des ecarts connus pour qu'aucun nouveau n'apparaisse.
    """

    SQL_LIMITS = {  # extrait de sql/20261214_demandes_devis_hardening.sql
        "prenom": 70, "telephone": 25, "email": 254, "commune": 90,
        "secteur": 120, "prestation": 200, "materiel": 240, "besoin": 1500,
        "creneau": 120, "page": 300, "referer": 500, "user_agent": 500,
    }
    KNOWN_GAPS = {"prenom", "telephone", "commune", "besoin", "secteur", "creneau"}

    def test_only_known_gaps(self):
        import validate_lead

        gaps = {
            name for name, limit in validate_lead.LIMITS.items()
            if name in self.SQL_LIMITS and limit > self.SQL_LIMITS[name]
        }
        self.assertEqual(gaps, self.KNOWN_GAPS)


if __name__ == "__main__":
    unittest.main(verbosity=2)
