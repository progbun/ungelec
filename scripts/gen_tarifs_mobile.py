# -*- coding: utf-8 -*-
"""Genere tarifs-mobile.html : grille de prix en vue mobile (theme sombre,
cartes), a partir de la meme source de donnees que gen_tarifs.py.

Aucun montant n'est ecrit dans ce script : CATEGORIES et DEPLACEMENTS
viennent de gen_tarifs (source unique des prix).
"""
from importlib import import_module
from pathlib import Path
import re
import sys
import unicodedata

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

g = import_module("gen_tarifs")

# Image du service associee a chaque categorie (assets existants du depot).
IMG = {
    "tarifs-electricite": "img/services/electricite-acti9.webp",
    "tarifs-recharge": "img/services/irve.webp",
    "tarifs-domotique": "img/services/domotique.webp",
    "tarifs-cameras": "img/services/cameras.webp",
    "tarifs-fourreau": "img/services/fourreau-telecom.webp",
    "tarifs-informatique": "img/services/informatique.webp",
    "tarifs-bricolage": "img/services/bricolage.webp",
}

DESCRIPTION = {
    "tarifs-electricite": "Remplacement, fourniture et pose, recherche de panne.",
    "tarifs-recharge": "Prise renforcee, Green'Up, compteur et borne murale.",
    "tarifs-domotique": "Ampoules, prises, capteurs, scenarios et applications.",
    "tarifs-cameras": "Camera, detecteur, interphone ou visiophone.",
    "tarifs-fourreau": "Reperage et deblocage du fourreau telecom.",
    "tarifs-informatique": "Ordinateur, tablette, imprimante, box et Wi-Fi.",
    "tarifs-bricolage": "Montage, fixations, joints, moustiquaire, electromenager.",
}

NOTE_IRVE = (
    "Cheminement de cable inclus : 5 metres maximum. "
    "Longueur supplementaire et travaux complementaires sur devis."
)


def slug(s):
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def prix_court(prix):
    """Montant principal affiche en gros (premiere valeur du libelle prix)."""
    return prix


def main():
    sections = []
    for idx, (cid, titre, rows, note) in enumerate(g.CATEGORIES, start=1):
        cards = []
        for (lib, prix), img in zip(rows, [IMG[cid]] * len(rows)):
            cards.append(
                '<div class="row">'
                f'<img src="{img}" alt="" width="88" height="88" loading="lazy">'
                "<div class=\"row-txt\">"
                f'<h3>{lib}</h3>'
                f'<p class="prix">{prix}</p>'
                "</div></div>"
            )
        notes = []
        if note:
            notes.append(str(note))
        sections.append(
            f'<section id="{slug(titre)}">'
            f"<h2>{idx}. {titre}</h2>"
            + "".join(cards)
            + "".join(notes)
            + "</section>"
        )

    dep = "".join(
        f'<div class="dep"><span>{a}</span><b>{b}</b></div>'
        for a, b in g.DEPLACEMENTS
    )

    body = "".join(sections)

    html = f"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,follow">
<title>Grille de prix (vue mobile) — UNGÉLEC</title>
<meta name="description" content="Grille de prix UNGÉLEC en vue mobile : électricité, borne de recharge (IRVE), domotique, caméras, fourreau telecom, informatique, petit bricolage.">
<link rel="icon" href="favicon-32.png">
<link rel="manifest" href="manifest.webmanifest">
<style>
:root {{ --bg:#0b0b0c; --card:#141416; --ink:#f5f5f5; --muted:#b8b8c0; --line:#26262a; --accent:#ffd54a; }}
* {{ box-sizing:border-box; }}
html {{ -webkit-text-size-adjust:100%; }}
body {{ margin:0; background:var(--bg); color:var(--ink);
  font:16px/1.5 system-ui,"Segoe UI",Roboto,Arial,sans-serif; padding-bottom:3rem; }}
.wrap {{ max-width:34rem; margin:0 auto; padding:0 1rem 2rem; }}
header {{ display:flex; align-items:center; gap:.75rem; padding:1rem 0; }}
header img {{ height:2rem; width:auto; }}
header a {{ color:var(--ink); text-decoration:none; font-weight:600; }}
.intro {{ color:var(--muted); font-size:.95rem; margin:0 0 1.5rem; }}
.intro a {{ color:var(--accent); }}
h2 {{ font-size:1.35rem; margin:2rem 0 .75rem; }}
section .row {{ display:grid; grid-template-columns:88px minmax(0,1fr); gap:1rem;
  padding:1rem 0; border-bottom:1px solid var(--line); }}
section .row img {{ width:88px; height:88px; object-fit:cover; border-radius:14px;
  background:#fff; }}
h3 {{ font-size:1.02rem; margin:.1rem 0 .15rem; }}
.prix {{ margin:0; color:var(--muted); font-weight:600; }}
.prix b, .prix strong {{ color:var(--ink); }}
.note {{ color:var(--muted); font-size:.85rem; margin:.35rem 0 1rem; }}
.dep {{ display:flex; justify-content:space-between; gap:1rem;
  padding:.8rem 0; border-bottom:1px solid var(--line); font-size:.95rem; }}
.dep b {{ white-space:nowrap; }}
.cta {{ display:block; text-align:center; margin:2rem auto 0; max-width:20rem;
  background:var(--accent); color:#101010; font-weight:700;
  padding:.9rem 1rem; border-radius:999px; text-decoration:none; }}
footer {{ color:var(--muted); font-size:.8rem; text-align:center; margin-top:1.5rem; }}
footer a {{ color:var(--muted); }}
</style>
</head>
<body>
<div class="wrap">
<header>
  <a href="index.html"><img src="logo_horizontal.svg" alt="UNGÉLEC"></a>
  <a href="tarifs.html">Vue complete</a>
</header>
<p class="intro">Vue mobile de la <a href="tarifs.html">grille de tarifs</a>.
Prix nets : TVA non applicable (article 293 B du CGI).</p>
{body}
<section>
  <h2>Deplacement</h2>
  {dep}
</section>
<a class="cta" href="contact.html">Demander un devis</a>
<footer>UNGÉLEC — electricien a Bourg-en-Bresse et l'Ain.
<a href="mentions-legales.html">Mentions legales</a></footer>
</div>
</body>
</html>
"""
    # Insecables comme ailleurs : chiffre + € jamais couper, "col : x".
    html = html.replace(" : ", "\u00a0: ")
    html = re.sub(r"(\d) €", r"\1&nbsp;€", html)
    html = re.sub(r"(\d) (\d{3})&nbsp;€", r"\1&nbsp;\2&nbsp;€", html)
    (ROOT / "tarifs-mobile.html").write_text(html, encoding="utf-8", newline="\r\n")
    print("OK tarifs-mobile.html")


if __name__ == "__main__":
    main()
