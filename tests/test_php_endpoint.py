"""Contrôles PHP sans envoi de mail ni données client."""
import os
import pathlib
import shutil
import subprocess
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent

@unittest.skipUnless(shutil.which("php"), "PHP CLI indisponible")
class PhpEndpoint(unittest.TestCase):
    def test_syntaxe_php(self):
        for p in ROOT.rglob("*.php"):
            with self.subTest(path=p.name):
                result = subprocess.run(["php", "-l", str(p)], capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)

    def test_refus_get(self):
        result = subprocess.run(["php", str(ROOT / "envoi-devis.php")],
                                env={**os.environ, "REQUEST_METHOD": "GET"},
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('"success":false', result.stdout)
