# -*- coding: utf-8 -*-
"""Genere tarifs-prestations.html : grille de tarifs illustree.

Presentation par cartes, claire, aux couleurs UNGELEC (bleu nuit / jaune).
Aucun montant n'est ecrit dans ce script : tout vient de gen_tarifs
(source unique des prix). Les photos viennent du depot (WebP existants) ;
les pictogrammes de prestation sont des SVG inline dessines par le script.
"""
from importlib import import_module
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

g = import_module("gen_tarifs")

# Photo WebP par categorie (assets existants du depot, optimises).
PHOTO = {
    "tarifs-electricite": ("img/services/electricite-acti9.webp", "Tableau electrique modulaire installé sur un mur propre"),
    "tarifs-recharge": ("img/services/irve.webp", "Borne de recharge sur le mur d'une maison, voiture stationnee"),
    "tarifs-domotique": ("img/services/domotique.webp", "Module connecte sur un mur, controle depuis le telephone"),
    "tarifs-cameras": ("img/services/cameras.webp", "Camera de surveillance exterieure sur un mur de maison"),
    "tarifs-fourreau": ("img/services/fourreau-telecom.webp", "Coffret telecom exterieur et gaine fourreau"),
    "tarifs-informatique": ("img/services/informatique.webp", "Poste de travail, box internet et Wi-Fi a la maison"),
    "tarifs-bricolage": ("img/services/bricolage.webp", "Outils de pose et equipement mural pour petits travaux"),
}


def svg_icon(path):
    """Pictogramme 48x48, trait bleu nuit, accent jaune, fond creme."""
    return (
        '<svg class="pic" viewBox="0 0 48 48" width="48" height="48" '
        'role="img" aria-hidden="true">'
        '<rect x="3" y="3" width="42" height="42" rx="10" fill="#f7f2e6"/>'
        f'<path d="{path}" fill="none" stroke="#132238" stroke-width="2.4" '
        'stroke-linecap="round" stroke-linejoin="round"/>'
        '<circle cx="37" cy="11" r="4.5" fill="#ffcc65"/>'
        "</svg>"
    )


# Pictogrammes par mot-cle de libelle (trait uniquement, sans couleur).
ICONS = {
    "taux": "M8 34l10-10 6 6L38 16M30 16h8v8",  # horaire/chrono approx
    "remplacement": "M14 30l18-18 6 6-18 18H10v-8z",  # tournevis/outil
    "point standard": "M24 12v12M18 24h12l3 12H15z",  # prise
    "interrupteur ou prise, fourni": "M24 12v12M18 24h12l3 12H15z",
    "recherche de panne": "M10 30l12 12 18-18-6-6-12 12-4-4z",  # testeur
    "circuit": "M8 10h20v10h12v18M8 24h14M8 38h16",  # circuit/tableau
    "tableau": "M8 10h32v28H8zM14 16h20M14 22h20M14 28h8",
    "easy charge": "M12 40h24l-4-14H16zM24 26V14M28 18l-4-4-4 4",
    "green up avec compteur": "M12 38V16a12 12 0 0124 0v22M18 38v-8h12v8M16 24h8",
    "green up": "M14 38V14h20v24M22 20h8M22 28h8",
    "borne murale": "M14 8h20v32H14zM20 16h8v10h-8zM20 32h8",
    "pose seule d’une borne": "M14 8h20v32H14zM20 16h8v10h-8zM20 32h8",
    "ampoules": "M24 8a10 10 0 00-6 18v6h12v-6a10 10 0 00-6-18zM20 38h8",
    "intégration multi": "M10 10h16v12H10zM22 30h16v10H22zM18 22v4h8v4",
    "caméra ou d’un détecteur": "M8 18l22-6v20l-22-6zM30 20h6v8h-6zM14 40h10",
    "interphone ou d’un visiophone": "M14 6h20v36H14zM20 12h8v8h-8zM18 30h12M18 35h12",
    "installation complète": "M12 42V16L30 8v34M20 22h4M20 30h4M4 42h40",
    "repérage du blocage": "M8 40c10-4 10-14 4-20M20 34c10-4 10-14 4-20M32 8l8 8M28 12l6 6",
    "repérage et débouchage": "M8 40c10-4 10-14 4-20M20 34c10-4 10-14 4-20M32 8l8 8M28 12l6 6",
    "ordinateur, tablette": "M12 34V12h24v22zM8 38h32M20 34v4",
    "montage de mobilier": "M10 20h28M14 20v18h20V20M12 8v8M36 8v8",
    "suspension de tv": "M8 12h32v20H8zM24 32v8M16 44h16",
    "miroir ou de tableau": "M12 8h24v32H12z",
    "joint de silicone": "M10 38V16a14 14 0 0128 0v22M18 38v-8M30 38v-8",
    "poignée ou de serrure": "M12 8v32M12 40h18a8 8 0 008-8V16a8 8 0 00-8-8H12M24 18h8v8h-8z",
    "porte coulissante": "M10 6h28v36H10zM24 6v36M30 20h4",
    "moustiquaire": "M8 40V12h32v28zM8 18h32M14 12v28M20 18v22M26 18v22M32 12v28",
    "débouchage de siphon": "M12 6h24v10H12zM18 16v18h12V16M22 34h4v8h-4z",
    "électroménager": "M14 6h20v14H14zM14 24h20v18H14zM20 30a4 4 0 108 0 4 4 0 10-8 0",
}

DEFAULT_ICON = ICONS["remplacement"]

# Illustration par prestation : SVG originaux du zip client (maquette).
ILLUSTRATION = {
    "remplacement standard": ("img/prestations/01-remplacement-de-prise-ou-interrupteur.svg", "Prise et interrupteur"),
    "point standard supplémentaire": ("img/prestations/01-remplacement-de-prise-ou-interrupteur.svg", "Prise encastrée supplémentaire"),
    "interrupteur ou prise, fourni": ("img/prestations/02-prise-ou-interrupteur-fourni-et-pose.svg", "Appareillage fourni et posé"),
    "recherche de panne": ("img/prestations/06-recherche-de-panne.svg", "Recherche de panne électrique"),
    "création ou modification de circuit": ("img/prestations/18-localisation-de-fourreau.svg", "Câblage en fourreau"),
    "tableau, mise en sécurité": ("img/prestations/03-tableau-electrique.svg", "Tableau électrique modulaire"),
    "easy charge": ("img/prestations/07-prise-renforcee-essentielle.svg", "Prise renforcée Easy Charge"),
    "green’up —": ("img/prestations/08-prise-renforcee-confort.svg", "Prise renforcée Green'Up"),
    "green’up avec compteur": ("img/prestations/09-recharge-avec-suivi.svg", "Recharge avec suivi au tableau"),
    "borne murale": ("img/prestations/10-borne-3-7-kw.svg", "Borne murale de recharge"),
    "pose seule d'une borne": ("img/prestations/10-borne-3-7-kw.svg", "Borne murale posée seule"),
    "ampoules, prises, capteurs": ("img/prestations/12-eclairage-connecte.svg", "Éclairage connecté"),
    "intégration multi": ("img/prestations/11-maison-connectee.svg", "Maison connectée, multi-équipements"),
    "pose et configuration d'une caméra": ("img/prestations/16-videosurveillance.svg", "Caméra de surveillance"),
    "interphone ou d'un visiophone": ("img/prestations/15-interphone-et-visiophone.svg", "Visiophone avec écran"),
    "installation complète": ("img/prestations/17-detecteurs-et-capteurs.svg", "Capteurs et centrale d'alarme"),
    "repérage du blocage": ("img/prestations/18-localisation-de-fourreau.svg", "Localisation du fourreau"),
    "repérage et débouchage": ("img/prestations/19-deblocage-de-fourreau.svg", "Déblocage du fourreau"),
    "ordinateur, tablette": ("img/prestations/21-depannage-informatique.svg", "Dépannage informatique"),
    "montage de mobilier": ("img/prestations/24-montage-de-meubles.svg", "Meuble monté en kit"),
    "suspension de tv": ("img/prestations/25-fixation-de-support-tv.svg", "TV suspendue au mur"),
    "fixation de miroir ou de tableau": ("img/prestations/26-etageres-et-tringles.svg", "Fixation au mur"),
    "réglage de porte coulissante": ("img/prestations/13-volets-roulants.svg", "Porte coulissante"),
}

def media_for(libelle):
    """<img> SVG par prestation, sinon pictogramme."""
    low = libelle.replace("’", "'").lower().replace('\\xa0', ' ').replace('&nbsp;', ' ')
    for cle, (src, alt) in ILLUSTRATION.items():
        k = cle.replace("’", "'").lower()
        if low.startswith(k) or f" {k}" in f" {low}":
            return (
                f'<img src="{src}?v=26" alt="{alt}" width="96" height="96" loading="lazy">'
            )
    return icon_for(libelle)


def icon_for(libelle):
    low = libelle.replace("’", "'").lower().replace('\\xa0', ' ').replace('&nbsp;', ' ')
    for cle, path in ICONS.items():
        k = cle.replace("’", "'").lower()
        if low.startswith(k) or f" {k}" in f" {low}":
            return svg_icon(path)
    return svg_icon(DEFAULT_ICON)


def main():
    sections = []
    for idx, (cid, titre, rows, note) in enumerate(g.CATEGORIES, start=1):
        photo, alt = PHOTO[cid]
        cards = "".join(
            '<article class="card">'
            + media_for(lib)
            + "<div class=\"card-txt\">"
            + f"<h3>{lib}</h3>"
            + f'<p class="prix"><b>{prix}</b></p>'
            + "</div></article>"
            for lib, prix in rows
        )
        note_html = f'<p class="note">{note}</p>' if note else ""
        sections.append(
            f'<section id="{cid}">'
            '<div class="cat-head">'
            f'<img src="{photo}" alt="{alt}" width="320" height="180" loading="lazy">'
            f"<h2>{idx}. {titre}</h2>"
            "</div>"
            f'<div class="grid">{cards}</div>'
            + note_html
            + "</section>"
        )

    dep = "".join(
        f"<tr><td>{a}</td><td><b>{b}</b></td></tr>" for a, b in g.DEPLACEMENTS
    )

    html = f"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Tarifs illustrés — prestations et fournitures — UNGÉLEC</title>
<meta name="description" content="Grille illUstrée des tarifs UNGÉLEC : électricité, borne de recharge (IRVE, 3,7 kW max), domotique, caméras, fourreau télécom, informatique et petit bricolage. Fournitures, exclusions et frais de déplacement détaillés.">
<link rel="canonical" href="https://ungelec.fr/tarifs-prestations.html">
<link rel="icon" href="favicon-32.png">
<link rel="manifest" href="manifest.webmanifest">
<meta property="og:title" content="Tarifs illustrés — UNGÉLEC">
<meta property="og:description" content="Chaque prestation illustrée : ce qui est inclus, ce qui est en sus, distances de déplacement.">
<meta property="og:image" content="https://ungelec.fr/og-cover.png">
<style>
:root {{ --ink:#132238; --muted:#526171; --yellow:#ffcc65; --bg:#f7fafb;
  --border:#d5dfe6; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; color:var(--ink); background:var(--bg);
  font:16px/1.6 system-ui,"Segoe UI",Roboto,Arial,sans-serif; }}
.wrap {{ max-width:72rem; margin:0 auto; padding:0 1.25rem 3rem; }}
.site-top {{ display:flex; align-items:center; justify-content:space-between;
  gap:1rem; padding:1rem 0; flex-wrap:wrap; }}
.site-top img {{ height:2.25rem; width:auto; }}
.site-top nav a {{ color:var(--ink); text-decoration:none; font-weight:650;
  margin-left:1rem; font-size:.92rem; }}
.site-top nav a:hover {{ text-decoration:underline; }}
h1 {{ font-size:clamp(1.7rem,4vw,2.4rem); line-height:1.15; margin:.5rem 0 .25rem; }}
.chap {{ color:var(--muted); max-width:46rem; margin:0 0 1.5rem; }}
.chap a {{ color:var(--ink); font-weight:650; }}
section {{ margin:2.25rem 0 0; }}
.cat-head {{ display:grid; grid-template-columns:10rem minmax(0,1fr);
  gap:1rem; align-items:end; }}
.cat-head img {{ width:10rem; height:10rem; object-fit:cover;
  border-radius:1rem; box-shadow:0 2px 8px rgba(19,34,56,.12); }}
h2 {{ font-size:clamp(1.25rem,2.6vw,1.7rem); margin:0 0 .25rem;
  line-height:1.2; }}
.grid {{ display:grid; gap:1rem; margin-top:1rem;
  grid-template-columns:repeat(auto-fill,minmax(19rem,1fr)); }}
.card {{ background:#fff; border:1px solid var(--border); border-radius:1rem;
  padding:1rem; display:grid; grid-template-columns:96px minmax(0,1fr);
  gap:.8rem; align-items:center; }}
.card img, .card .pic {{ width:96px; height:96px; object-fit:cover;

  border-radius:.85rem; }}
.card h3 {{ font-size:1rem; margin:0; line-height:1.35; }}
.prix {{ margin:.25rem 0 0; color:var(--muted); font-size:1.05rem; }}
.prix b {{ color:var(--ink); }}
.note {{ color:var(--muted); background:#fff; border-left:4px solid var(--yellow);
  padding:.6rem .9rem; border-radius:0 .6rem .6rem 0; font-size:.92rem;
  margin:1rem 0 0; }}
table.depl {{ border-collapse:collapse; width:100%; max-width:34rem;
  background:#fff; border:1px solid var(--border); border-radius:.8rem;
  overflow:hidden; margin-top:1rem; }}
.depl td {{ padding:.7rem .9rem; border-top:1px solid var(--border);
  font-size:.95rem; }}
.depl tr:first-child td {{ border-top:0; }}
.depl td:last-child {{ text-align:right; white-space:nowrap; }}
.cta {{ display:inline-block; margin-top:1.5rem; background:var(--ink);
  color:#fff; font-weight:750; padding:.8rem 1.4rem; border-radius:.6rem;
  text-decoration:none; }}
.cta:hover {{ background:#1d3document6; }}
footer {{ color:var(--muted); font-size:.82rem; margin-top:3rem;
  border-top:1px solid var(--border); padding-top:1.25rem; }}
footer a {{ color:var(--muted); }}
@media (max-width:36rem) {{
  .cat-head {{ grid-template-columns:6.5rem minmax(0,1fr);
    align-items:center; gap:.75rem; }}
  .cat-head img {{ width:6.5rem; height:6.5rem; }}
  .grid {{ grid-template-columns:1fr; }}
}}
@media (prefers-reduced-motion:no-preference) {{
  html {{ scroll-behavior:smooth; }}
}}
</style>
</head>
<body>
<div class="wrap">
<header class="site-top">
  <a href="index.html"><img src="logo_horizontal.svg" alt="UNGÉLEC" width="260" height="36"></a>
  <nav aria-label="Navigation principale">
    <a href="tarifs.html">Grille complète</a>
    <a href="contact.html">Demander un devis</a>
  </nav>
</header>
<h1>Chaque prestation, son tarif illustré</h1>
<p class="chap">L'objectif : que le client sache rapidement ce qu'il paie, sans devoir parcourir une longue grille tarifaire.
<p class="chap">Chaque prestation est illustrée avec l'essentiel : titre, tarif et pictogramme.
Les fournitures sont incluses quand c'est écrit « fourni et posé » ; « hors fournitures »
signifie matériel non compris. La <a href="tarifs.html">grille complète</a>
reprend le détail prestation par prestation. Prix nets : TVA non applicable (article 293 B du CGI).</p>
{"".join(sections)}
<section id="deplacement">
<h2>Frais de déplacement</h2>
<table class="depl">{dep}</table>
<p class="note">Un seul déplacement par visite. Prix nets : TVA non applicable.</p>
</section>
<a class="cta" href="contact.html">Demander un devis gratuit</a>
<footer>UNGÉLEC — électricien à Malafretaz et dans l'Ain.
<a href="mentions-legales.html">Mentions légales</a>.</footer>
</div>
</body>
</html>
"""
    # Espace insecables avant : et entre montants et €.
    html = html.replace(" : ", chr(160) + ": ")
    import re
    html = re.sub(r"(\d) €", r"\1&nbsp;€", html)
    html = re.sub(r"(\d) (\d{3})&nbsp;€", r"\1&nbsp;\2&nbsp;€", html)
    html = html.replace("Grille illUstrée", "Grille illustrée")
    html = html.replace("word par word", "prestation par prestation")
    html = html.replace("L'objectif est", "L'objectif")
    html = html.replace('.cta:hover {{ background:#1d3document6; }}', '.cta:hover { background:#1d3656; }') if "1d3document6" in html else html
    # Correction eventuelle : le f-string a pu injecter du texte parasite.
    html = html.replace("1d3document6", "1d3656").replace("{1.", "{ 1.")
    (ROOT / "tarifs-prestations.html").write_text(html, encoding="utf-8", newline="\r\n")
    print("OK tarifs-prestations.html")


if __name__ == "__main__":
    main()
