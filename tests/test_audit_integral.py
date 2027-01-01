"""Contrôles explicites non intrusifs pour l'audit du 01/01/2027."""
import html
import re
import subprocess
import sys
import unittest
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
def read(n):
    return (ROOT / n).read_text(encoding="utf-8")

class AuditIntegral(unittest.TestCase):
    def test_sitemap_deterministe(self):
        tree = ET.fromstring(read("sitemap.xml"))
        ns = {"s":"http://www.sitemaps.org/schemas/sitemap/0.9"}
        self.assertEqual(len(tree.findall("s:url",ns)), 38)
        self.assertEqual(tree.findall(".//s:lastmod",ns), [])

    def test_politique_geolocalisation(self):
        header = next(l for l in read(".htaccess").splitlines() if "Permissions-Policy" in l)
        self.assertIn("geolocation=(self)", header)
        self.assertIn("camera=()", header)
        self.assertIn("microphone=()", header)

    def test_pas_de_vieille_regle_tarifaire_sur_site(self):
        for name in ("index.html","tarifs.html","faq.html","depannage-electrique.html","llms.txt","llms-full.txt","live-llms-full.txt"):
            text = html.unescape(read(name)).replace("\xa0"," ")
            self.assertNotRegex(text, r"(?i)heure supplémentaire entamée|article 293 B du CGI", name)

    def test_canonique_source_unique(self):
        result = subprocess.run([sys.executable, str(ROOT/"scripts/gen_sync_content.py"), "--check"],
                                text=True,capture_output=True)
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)

    def test_remplacement_devis_non_recu(self):
        self.assertIn("Cette page ne confirme pas la réception", read("merci.html"))
        self.assertIn("Le site ne peut pas vérifier sa réception", read("index.html"))

    def test_llms_identique(self):
        self.assertEqual(read("llms-full.txt"),read("live-llms-full.txt"))

    def test_navigation_canonique(self):
        for page in ("index.html","tarifs.html","zone.html","faq.html"):
            nav = re.search(r'<nav class="nav".*?</nav>',read(page),re.S).group()
            for slug in ("services","tarifs","contact","zone","realisations","faq"):
                self.assertIn(f'href="/{slug}.html"',nav)

    def test_inventaire_canonique_liens_et_jsonld(self):
        import json
        from collections import Counter
        from html.parser import HTMLParser
        from urllib.parse import urlparse, unquote, urljoin
        class Parser(HTMLParser):
            def __init__(self):
                super().__init__()
                self.urls, self.canon, self.blocks, self.ids = [], [], [], []
                self.buffer = None
            def handle_starttag(self, tag, attrs):
                a = dict(attrs)
                if tag in ("a","link","script","img","iframe","source"):
                    href = a.get("href") or a.get("src")
                    if href: self.urls.append(href)
                if tag == "link" and a.get("rel") == "canonical":
                    self.canon.append(a["href"])
                if "id" in a: self.ids.append(a["id"])
                if tag == "script" and a.get("type") == "application/ld+json":
                    self.buffer = ""
            def handle_data(self, data):
                if self.buffer is not None: self.buffer += data
            def handle_endtag(self, tag):
                if tag == "script" and self.buffer is not None:
                    self.blocks.append(self.buffer)
                    self.buffer = None
        ns={"s":"http://www.sitemaps.org/schemas/sitemap/0.9"}
        urls=[e.text for e in ET.fromstring(read("sitemap.xml")).findall(".//s:loc",ns)]
        for url in urls:
            with self.subTest(url=url):
                dest=ROOT/unquote(urlparse(url).path.strip("/"))
                if dest.is_dir(): dest=dest/"index.html"
                parser=Parser(); parser.feed(dest.read_text(encoding="utf-8"))
                self.assertEqual(parser.canon,[url])
                self.assertFalse([x for x,c in Counter(parser.ids).items() if c>1])
                for blob in parser.blocks: json.loads(blob)
                for href in parser.urls:
                    resolved=urlparse(urljoin(url,href))
                    if resolved.hostname!="ungelec.fr":continue
                    target=ROOT/unquote(resolved.path.strip("/"))
                    if target.is_dir():target=target/"index.html"
                    self.assertTrue(target.is_file(), f"{url} : {href} inexistant")
