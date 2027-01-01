# -*- coding: utf-8 -*-
"""Tests déterministes des exclusions du déploiement OVH (aucun FTP)."""
import io
import pathlib
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest import mock

from scripts import deploy_ovh


def build_tree(root: pathlib.Path) -> None:
    files = [
        "index.html", "tarifs.html", "assets/pages.css", "img/logo.png",
        "depannage-electrice-preview.html",  # maquette locale à exclure
        "_s1.png", "_check_phrase.png",      # scratch
        "audit.log",                          # journal local
        "node_modules/foo/index.js",          # dépendances
        "tests/test_x.py", ".pytest_cache/v/cache/x",
        "__pycache__/mod.cpython.pyc", "test-results/out.xml",
    ]
    for rel in files:
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(b"x")


class ExclusionsTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self._tmp.name)
        build_tree(self.root)

    def tearDown(self):
        self._tmp.cleanup()

    def test_sends_only_real_pages_and_assets(self):
        will_send, _ = deploy_ovh.deploy_plan(self.root)
        self.assertEqual(will_send, ["assets/pages.css", "img/logo.png", "index.html", "tarifs.html"])

    def test_excluded_each_reason(self):
        for rel in ["node_modules/foo/index.js", "tests/test_x.py",
                    ".pytest_cache/v/cache/x", "depannage-electrice-preview.html",
                    "_s1.png", "_check_phrase.png", "audit.log"]:
            excluded, reason = deploy_ovh.is_excluded(pathlib.PurePosixPath(rel))
            self.assertTrue(excluded, rel)
            self.assertTrue(reason, rel)

    def test_preview_canonical_override(self):
        rel = pathlib.PurePosixPath("depannage-electrice-preview.html")
        with mock.patch.object(deploy_ovh, "CANONICAL_PREVIEW_PAGES", {rel.name}):
            excluded, _ = deploy_ovh.is_excluded(rel)
        self.assertFalse(excluded)

    def test_dry_run_deterministic_no_network(self):
        outs = []
        for _ in range(2):
            buffer = io.StringIO()
            with redirect_stdout(buffer):
                deploy_ovh.dry_run(self.root)
            outs.append(buffer.getvalue())
        self.assertEqual(outs[0], outs[1])
        self.assertIn("SEND index.html", outs[0])
        self.assertIn("SEND tarifs.html", outs[0])
        self.assertNotIn("node_modules", outs[0].split("-- Ignorés")[0])
        self.assertIn("SKIP _check_phrase.png (motif d'exclusion ^_)", outs[0])
        self.assertIn("SKIP depannage-electrice-preview.html", outs[0])

    def test_obsolete_report_written_and_no_deletion(self):
        report = deploy_ovh.obsolete_remote_report(
            ["vieux.html", "index.html"], {"index.html"}, self.root, "/ungelec-backups/www.zip")
        self.assertEqual(report, self.root / "distants-a-exclure-soumis-a-validation.md")
        text = report.read_text(encoding="utf-8")
        self.assertIn("www/vieux.html", text)
        self.assertIn("/ungelec-backups/www.zip", text)
        self.assertIn("soumis à validation", text)
        self.assertIn("- `www/vieux.html`", text)
        # index.html n'est PAS dans la liste des obsolètes : rien n'est supprimé.
        self.assertNotIn("`www/index.html`", text)

    def test_obsolete_report_none_when_nothing_obsolete(self):
        self.assertIsNone(deploy_ovh.obsolete_remote_report(["index.html"], {"index.html"}, self.root))

    def test_files_to_deploy_real_repo_has_no_excluded_files(self):
        with mock.patch.object(deploy_ovh, "ROOT", self.root):
            files = deploy_ovh.files_to_deploy()
        rels = [f.as_posix() for f in files]
        self.assertNotIn("depannage-electrice-preview.html", rels)
        self.assertNotIn("_s1.png", rels)


if __name__ == "__main__":
    unittest.main()
