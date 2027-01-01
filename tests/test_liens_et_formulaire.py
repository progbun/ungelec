"""Non-regression S01 A01/A02 : liens internes et formulaire d'accueil.

A01 : aucun lien HTML ne doit pointer vers index.html (301 vers /).
A02 : le formulaire d'accueil ne doit plus declarer une action mailto morte ;
      avec JavaScript, le gestionnaire inline (dialogue #compose + Supabase) est
      inchange ; sans JavaScript, l'action reelle est l'endpoint du site
      /envoi-devis.php, deja utilise par le formulaire pro.

Aucun reseau, aucune ecriture : lecture statique des fichiers du depot.
Lancement : python -m unittest tests.test_liens_et_formulaire -v
"""

import os
import re
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

HTML = sorted(
    [f for f in os.listdir(ROOT) if f.endswith(".html")]
    + [os.path.join("carte", "index.html")]
)


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as handle:
        return handle.read()


class TestLiensIndex(unittest.TestCase):
    def test_aucun_lien_vers_index_html(self):
        fautifs = []
        for rel in HTML:
            contenu = read(rel)
            for motif in ('href="index.html', "href='index.html", 'href="/index.html'):
                if motif in contenu:
                    fautifs.append((rel, motif))
        self.assertEqual(fautifs, [], "liens vers index.html restants : %s" % fautifs)

    def test_aucun_lien_absolu_index_html(self):
        for rel in HTML:
            self.assertNotIn("https://ungelec.fr/index.html", read(rel), rel)

    def test_ancres_et_query_conservees(self):
        # Les reecritures doivent garder fragment et query.
        tarifs = read("tarifs.html")
        self.assertIn('href="/#accueil"', tarifs)
        self.assertIn('href="/#contact"', tarifs)
        self.assertIn('href="/"', tarifs)
        self.assertNotIn('href="index.html', tarifs)
        self.assertTrue(
            any('href="/?prestation=electricite#contact"' in read(rel) for rel in HTML),
            "variante ?prestation=...#contact absente apres reecriture",
        )
        self.assertTrue(
            any('href="/?prestation=informatique#contact"' in read(rel) for rel in HTML),
            "variante ?prestation=informatique#contact absente apres reecriture",
        )
        self.assertTrue(
            any('href="/#services/electricite"' in read(rel) for rel in HTML),
            "ancre #services/electricite absente apres reecriture",
        )

    def test_autres_liens_intacts(self):
        # Les cibles hors accueil ne doivent pas avoir ete touchees.
        self.assertIn('href="zone.html">Vérifier ma commune', read("index.html"))
        self.assertIn('href="tarifs.html"', read("index.html"))
        self.assertIn('href="https://wa.me/33681924029"', read("index.html"))

    def test_popup_carte_sans_index_html(self):
        js = read(os.path.join("js", "travel-map.js"))
        self.assertNotIn('href="index.html', js)
        self.assertIn('href="/#contact"', js)


class TestFormulaireAccueil(unittest.TestCase):
    def setUp(self):
        self.html = read("index.html")
        balise = re.search(r'<form id="request"[^>]*>', self.html)
        self.assertIsNotNone(balise, 'formulaire #request absent')
        assert balise is not None
        self.tag = balise.group(0)

    def test_action_reelle_du_site(self):
        self.assertIn('action="/envoi-devis.php"', self.tag)
        self.assertIn('method="post"', self.tag)
        self.assertIn('enctype="multipart/form-data"', self.tag)
        self.assertNotIn("mailto:", self.tag)
        self.assertNotIn('enctype="text/plain"', self.tag)

    def test_endpoint_existe(self):
        self.assertTrue(os.path.isfile(os.path.join(ROOT, "envoi-devis.php")))

    def test_boutons_utilisables_sans_javascript(self):
        for canal in ("email", "whatsapp"):
            bouton = re.search(
                r'<button[^>]*data-quote-channel="%s"[^>]*>' % canal, self.html
            )
            self.assertIsNotNone(bouton, "bouton %s absent" % canal)
            assert bouton is not None
            self.assertNotIn("disabled", bouton.group(0), "bouton %s desactive" % canal)

    def test_gestionnaire_js_inline_inchange(self):
        # Mecanisme reel de l'accueil : dialogue #compose + honeypot + lead Supabase
        # DiffeRre (ENV-4 2026-12-28 : aucun envoi Supabase a la preparation).
        self.assertIn("const form = document.getElementById('request');", self.html)
        self.assertIn("compose.showModal();", self.html)
        # La preparation ne declenche pas d'envoi Supabase :
        submit_zone = self.html[self.html.find("form.addEventListener('submit'"):self.html.find("compose.showModal();")]
        self.assertNotIn("window.ungelecLead(", submit_zone, "lead envoye a la preparation (abandon possible)")
        # La confirmation utilisateur declenche l'envoi du lead differ�.
        confirm = self.html[self.html.find("confirmSent.addEventListener"):]
        self.assertIn("request.lead && window.ungelecLead", confirm)
        self.assertNotIn("lead.user_agent", self.html)
        self.assertNotIn("lead.referer", self.html)
        self.assertNotIn("navigator.userAgent", submit_zone + confirm)
        self.assertIn('<script src="supabase-leads.js"></script>', self.html)
        self.assertIn("data.get('site_web')", self.html)

    def test_honeypot_reconnu_par_le_php(self):
        php = read("envoi-devis.php")
        self.assertIn("champ($donnees, 'site_web') !== ''", php)
        self.assertIn("'site_web', 'page']", php)


if __name__ == "__main__":
    unittest.main(verbosity=2)
