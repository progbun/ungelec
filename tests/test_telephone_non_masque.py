"""Non-regression P1 : aucun telephone masque dans les fichiers publics.

Defaut corrige : un numero masque (indicatif +33 suivi d'asterisques) avait ete
ecrit dans le JSON-LD et deux href tel: de pro-partenariats.html, ainsi que
dans un href tel: de envoi-devis.php. Un tel: ou un champ JSON-LD "telephone"
ne doit jamais contenir d'asterisque, et doit porter un numero complet.

Exception connue : index.html cite le numero court OVH 1007 (4 chiffres) dans
un href tel:, ce n'est pas un mobile tronque.

Aucun reseau, aucune ecriture : lecture statique des fichiers du depot.
Lancement : python -m unittest tests.test_telephone_non_masque -v
"""

import os
import re
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

EXTENSIONS = (".html", ".htm", ".php", ".js", ".json", ".txt", ".md", ".xml", ".webmanifest")
DOSSIERS_PUBLICS = ("js", "data", "carte")


def fichiers_publics():
    """Fichiers servis ou documentation publique, hors outillage interne."""
    relatifs = []
    for nom in sorted(os.listdir(ROOT)):
        chemin = os.path.join(ROOT, nom)
        if os.path.isfile(chemin) and nom.lower().endswith(EXTENSIONS):
            relatifs.append(nom)
    for dossier in DOSSIERS_PUBLICS:
        base = os.path.join(ROOT, dossier)
        for racine, _dirs, fichiers in os.walk(base):
            for nom in sorted(fichiers):
                if nom.lower().endswith(EXTENSIONS):
                    chemin = os.path.join(racine, nom)
                    relatifs.append(os.path.relpath(chemin, ROOT).replace("\\", "/"))
    return relatifs


def lire(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8", errors="replace") as handle:
        return handle.read()


def occurrences(contenu):
    """Retourne (genre, valeur) pour chaque telephone declare dans le fichier."""
    trouvees = []
    for valeur in re.findall(r"tel:[^\"'\s<>)]*", contenu, re.IGNORECASE):
        trouvees.append(("tel:", valeur))
    for valeur in re.findall(r'"telephone"\s*:\s*"([^"]*)"', contenu):
        trouvees.append(("jsonld", valeur))
    return trouvees


def chiffres(valeur):
    return "".join(c for c in valeur if c.isdigit())


class TestTelephoneNonMasque(unittest.TestCase):
    def test_aucun_asterisque_dans_un_telephone(self):
        fautifs = []
        for rel in fichiers_publics():
            for genre, valeur in occurrences(lire(rel)):
                if "*" in valeur:
                    fautifs.append((rel, genre, len(valeur)))
        self.assertEqual(fautifs, [], "telephones masques restants : %s" % fautifs)

    def test_tel_href_non_tronque(self):
        # Un href tel: porte au moins 4 chiffres (1007 chez OVH est legitime).
        fautifs = []
        for rel in fichiers_publics():
            for genre, valeur in occurrences(lire(rel)):
                if genre == "tel:" and len(chiffres(valeur)) < 4:
                    fautifs.append((rel, len(chiffres(valeur))))
        self.assertEqual(fautifs, [], "href tel: tronques : %s" % fautifs)

    def test_jsonld_telephone_complet(self):
        # Le champ structure telephone doit etre un numero complet (10+ chiffres).
        fautifs = []
        for rel in fichiers_publics():
            for genre, valeur in occurrences(lire(rel)):
                if genre == "jsonld" and len(chiffres(valeur)) < 10:
                    fautifs.append((rel, len(chiffres(valeur))))
        self.assertEqual(fautifs, [], "telephone JSON-LD tronque : %s" % fautifs)

    def test_pages_corrigees_coherentes(self):
        # Les quatre declarations historiquement masquees portent le meme numero,
        # au format E.164 (indicatif international +33).
        numeros = set()
        for rel in ("pro-partenariats.html", "envoi-devis.php"):
            for _genre, valeur in occurrences(lire(rel)):
                numeros.add(chiffres(valeur))
        self.assertTrue(numeros, "aucun telephone declare dans les fichiers corriges")
        self.assertEqual(numeros, {"33681924029"}, "numeros divergents dans les fichiers corriges")
        for rel in ("pro-partenariats.html", "envoi-devis.php"):
            for genre, valeur in occurrences(lire(rel)):
                if genre == "tel:":
                    self.assertTrue(valeur.startswith("tel:+336"), rel)
                else:
                    self.assertTrue(valeur.startswith("+336"), rel)


if __name__ == "__main__":
    unittest.main(verbosity=2)
