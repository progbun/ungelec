#!/usr/bin/env python3
"""Verifications obligatoires confidentialite / securite avant tout deploiement UNGELEC.

Exit 0 = conforme, exit 1 = violation. Integre a la CI (tests.yml) : tout
deploiement passe par ces controles.
"""
import pathlib
import re
import sys

RACINE = pathlib.Path(__file__).resolve().parent.parent
ERREURS: list[str] = []


def _minimisation_texte(t):
    """True si user_agent/referrer est ACTIVEMENT envoye (hors commentaires/tests)."""
    for ligne in t.splitlines():
        s = ligne.strip()
        if s.startswith("//") or s.startswith("*") or s.startswith("#"):
            continue
        if "plus collect" in s or "toHaveProperty" in s or "ne sont plus" in s:
            continue
        if re.search(r"user_agent\s*[:=,]|document\.referrer|navigator\.userAgent", s):
            return True
    return False


def controle_1_stockage_hors_web():
    """Le stockage des demandes ne doit pas etre sous l'arbre public."""
    php = (RACINE / "envoi-devis.php").read_text(encoding="utf-8", errors="replace")
    if "donnees-hors-web" not in php:
        ERREURS.append("envoi-devis.php : pas de dossier donnees-hors-web (stockage hors arbre web absent)")
    if re.search(r"dossier_donnees\s*=\s*__DIR__\s*\.\s*['\"]/donnees", php):
        ERREURS.append("envoi-devis.php : stockage programme dans l'arbre public /donnees")


def controle_2_defense_donnees():
    """donnees/.htaccess doit refuser tout acces par defaut (defense en profondeur)."""
    ht = RACINE / "donnees" / ".htaccess"
    if ht.exists():
        t = ht.read_text(encoding="utf-8", errors="replace").lower()
        if "require all denied" not in t and "deny from all" not in t:
            ERREURS.append("donnees/.htaccess present sans Require all denied")


def controle_3_minimisation():
    """Aucun envoi d'agent utilisateur ni de referer vers Supabase (ENV-4)."""
    cibles = [(RACINE / "index.html", "index.html")]
    cibles += [(f, str(f.relative_to(RACINE))) for f in (RACINE / "js").rglob("*.js")]
    if (RACINE / "supabase-leads.js").exists():
        cibles.append((RACINE / "supabase-leads.js", "supabase-leads.js"))
    for f, nom in cibles:
        t = f.read_text(encoding="utf-8", errors="replace")
        est_racine_lead = nom == "supabase-leads.js"
        if not est_racine_lead and "supabase" not in t.lower() and nom != "index.html":
            continue
        if _minimisation_texte(t):
            ERREURS.append(f"{nom} : user_agent/referrer envoye (minimisation violee)")


def controle_4_sous_traitants():
    """Aucun sous-traitant retire (web3forms) dans le code ou la CSP (ENV-7)."""
    for f in [RACINE / "config.js", RACINE / ".htaccess", RACINE / "index.html"]:
        t = f.read_text(encoding="utf-8", errors="replace")
        if "web3forms" in t.lower():
            ERREURS.append(f"{f.name} : web3forms encore present (sous-traitant non declare)")


def controle_5_politique_fidele():
    """La politique doit nommer les processeurs reels avec leurs localisations."""
    pol = (RACINE / "politique-confidentialite.html").read_text(encoding="utf-8", errors="replace")
    if "Supabase" not in pol:
        ERREURS.append("politique : Supabase non declaree")
    if "tats-Unis" not in pol:
        ERREURS.append("politique : localisation Supabase (Etats-Unis) non declaree")
    if "web3forms" in pol.lower():
        ERREURS.append("politique : web3forms encore declare")


def controle_6_purge_codee():
    """La purge 12 mois doit rester codee (duree de conservation documentee)."""
    php = (RACINE / "envoi-devis.php").read_text(encoding="utf-8", errors="replace")
    if "purge" not in php.lower() or "12" not in php:
        ERREURS.append("envoi-devis.php : purge 12 mois absente")


def controle_7_secrets():
    """Aucun secret dans les fichiers servis."""
    motifs = re.compile(r"(sbp_[a-z0-9]{20,}|apikey=|Bearer [A-Za-z0-9_\-]{20,}|sk-[A-Za-z0-9]{16,})")
    for f in list((RACINE / "js").rglob("*.js")) + [RACINE / "index.html", RACINE / "config.js"]:
        if f.exists() and motifs.search(f.read_text(encoding="utf-8", errors="replace")):
            ERREURS.append(f"{f.relative_to(RACINE)} : motif de secret detecte")


CONTROLES = [
    controle_1_stockage_hors_web,
    controle_2_defense_donnees,
    controle_3_minimisation,
    controle_4_sous_traitants,
    controle_5_politique_fidele,
    controle_6_purge_codee,
    controle_7_secrets,
]


def main():
    for c in CONTROLES:
        try:
            c()
        except Exception as exc:  # un controle plante = non conforme
            ERREURS.append(f"{c.__name__} : erreur {exc}")
    if ERREURS:
        for e in ERREURS:
            print(f"VIOLATION confidentialite/securite : {e}")
        return 1
    print("7/7 controles confidentialite/securite OK (stockage hors web, defense "
          "donnees, minimisation, sous-traitants, politique fidele, purge, secrets)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
