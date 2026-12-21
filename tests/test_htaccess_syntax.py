"""Garde-fou syntaxique .htaccess : un drapeau mal place fait un HTTP 500 site entier."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FLAGS = re.compile(r"\[[A-Za-z0-9,=]+\]$")


def test_drapeaux_rewriterule_dans_les_crochets():
    lignes = (ROOT / ".htaccess").read_text(encoding="utf-8", errors="replace").splitlines()
    regles = [l.strip() for l in lignes if l.strip().startswith("RewriteRule")]
    assert regles, "aucune RewriteRule trouvee"
    for r in regles:
        assert FLAGS.search(r), f"drapeaux hors crochets: {r}"


def test_aucun_drapeau_apres_crochet():
    texte = (ROOT / ".htaccess").read_text(encoding="utf-8", errors="replace")
    assert not re.search(r"\[[^\]]*\],\s*[A-Z]", texte), "drapeau orphelin apres ]"
