# -*- coding: utf-8 -*-
"""UNGÉLEC — génère les aperçus (maquettes) des pages prestations :
même trame que domotique-preview.html : hero scindé + démo interactive,
puis les sections existantes de la page en ligne, inchangées.

Sortie : <slug>-preview.html à côté des pages en ligne. noindex.
"""
import re, pathlib, html

ROOT = pathlib.Path(__file__).resolve().parent
# téléphone et lien WhatsApp : repris tels quels depuis la page source (jamais retapés)


# ---------------------------------------------------------------- SVG démos
def svg_tableau():
    brk = []
    rows = [("ecl", 66), ("prises", 136), ("chauffe", 206)]
    for cls, y in rows:
        for x in (40, 76, 112):
            brk.append(f'<rect x="{x}" y="{y}" width="30" height="26" rx="3"/>')
            brk.append(f'<rect class="brk__lever" x="{x+6}" y="{y+10}" width="18" height="6" rx="2"/>')
    groups = "".join(
        f'<g class="brk brk--{cls}">{"".join(brk[i*6:(i+1)*6])}</g>'
        for i, (cls, y) in enumerate(rows))
    return f'''<svg viewBox="0 0 440 320" role="img" aria-label="Tableau électrique : trois circuits et un différentiel 30 mA">
  <rect class="demo__board" x="18" y="22" width="192" height="276" rx="12"/>
  <text class="demo__cap" x="36" y="48">TABLEAU</text>
  {groups}
  <rect x="40" y="248" width="70" height="30" rx="3" fill="#2f6f8f"/>
  <rect class="brk__lever" x="46" y="259" width="22" height="6" rx="2" fill="#dff0ff"/>
  <text class="demo__cap" x="118" y="268">30 mA</text>
  <path class="demo__wire" d="M210 79 H250"/>
  <path class="demo__wire" d="M210 149 H250"/>
  <path class="demo__wire" d="M210 219 H250"/>
  <g class="zone zone--ecl">
    <circle class="zone__lamp" cx="292" cy="70" r="13"/>
    <path d="M292 83 V92" stroke="#8fa6bc" stroke-width="2"/>
    <path d="M276 62 l-6-6 M308 62 l6-6 M292 54 v-8" stroke="#8fa6bc" stroke-width="2" stroke-linecap="round"/>
  </g>
  <g class="zone zone--prises">
    <rect x="266" y="126" width="52" height="46" rx="7" fill="#16273c" stroke="#8fa6bc" stroke-width="2"/>
    <circle cx="283" cy="145" r="4" fill="#8fa6bc"/><circle cx="301" cy="145" r="4" fill="#8fa6bc"/>
    <path d="M292 155 v9" stroke="#8fa6bc" stroke-width="2"/>
  </g>
  <g class="zone zone--chauffe">
    <rect x="266" y="196" width="52" height="52" rx="7" fill="#16273c" stroke="#8fa6bc" stroke-width="2"/>
    <path d="M274 226 q7-9 14 0 t14 0" stroke="#8fa6bc" stroke-width="2.4" fill="none"/>
    <path d="M292 208 v10" stroke="#8fa6bc" stroke-width="2"/>
  </g>
  <circle class="demo__dot" cx="410" cy="70" r="6"/>
  <circle class="demo__dot" cx="410" cy="149" r="6"/>
  <circle class="demo__dot" cx="410" cy="222" r="6"/>
  <g class="demo__alarm"><circle cx="352" cy="40" r="15" fill="#e0553f"/>
    <path d="M352 32 v10 M352 47 v1.5" stroke="#fff" stroke-width="2.6" stroke-linecap="round"/></g>
  <g class="demo__ok"><circle cx="352" cy="40" r="15" fill="#37d67a"/>
    <path d="M344 41 l6 6 11-13" stroke="#08111d" stroke-width="3" fill="none" stroke-linecap="round"/></g>
</svg>'''


def svg_diff():
    return '''<svg viewBox="0 0 440 300" role="img" aria-label="Comparaison d’un tableau ancien et d’un tableau protégé par différentiels 30 mA">
  <g class="diff__pane diff__old">
    <rect class="demo__board" x="16" y="40" width="190" height="228" rx="10"/>
    <text class="demo__cap" x="32" y="64">VERS 1975</text>
    <rect x="36" y="84" width="26" height="32" rx="4" fill="#b98a4b"/><circle cx="49" cy="84" r="7" fill="#8d6a34"/>
    <rect x="72" y="84" width="26" height="32" rx="4" fill="#b98a4b"/><circle cx="85" cy="84" r="7" fill="#8d6a34"/>
    <rect x="108" y="84" width="26" height="32" rx="4" fill="#b98a4b"/><circle cx="121" cy="84" r="7" fill="#8d6a34"/>
    <rect x="144" y="84" width="26" height="32" rx="4" fill="#b98a4b"/><circle cx="157" cy="84" r="7" fill="#8d6a34"/>
    <rect x="36" y="140" width="134" height="14" rx="4" fill="#6b5a3a"/>
    <rect x="36" y="166" width="100" height="14" rx="4" fill="#6b5a3a"/>
    <path d="M36 206 h134" stroke="#6b5a3a" stroke-width="2" stroke-dasharray="6 5"/>
    <text class="demo__lbl" x="36" y="228" style="fill:#8d7a58">pas de terre</text>
  </g>
  <g class="diff__pane diff__new">
    <rect class="demo__board" x="234" y="40" width="190" height="228" rx="10"/>
    <text class="demo__cap" x="250" y="64">NF C 15-100</text>
    <rect x="250" y="80" width="22" height="24" rx="3" fill="#2f6f8f"/><rect x="278" y="80" width="22" height="24" rx="3" fill="#2f6f8f"/>
    <rect x="306" y="80" width="22" height="24" rx="3" fill="#2f6f8f"/><rect x="334" y="80" width="22" height="24" rx="3" fill="#2f6f8f"/>
    <rect x="250" y="112" width="22" height="24" rx="3" fill="#2f6f8f"/><rect x="278" y="112" width="22" height="24" rx="3" fill="#2f6f8f"/>
    <rect x="306" y="112" width="22" height="24" rx="3" fill="#2f6f8f"/><rect x="334" y="112" width="22" height="24" rx="3" fill="#2f6f8f"/>
    <rect x="250" y="150" width="106" height="28" rx="3" fill="#3f86a8"/>
    <text class="demo__lbl" x="254" y="169" style="fill:#dff0ff">30 mA</text>
    <rect x="368" y="80" width="34" height="58" rx="3" fill="#3f86a8"/>
    <rect x="250" y="196" width="152" height="10" rx="5" fill="#37d67a"/>
    <text class="demo__lbl" x="250" y="228" style="fill:#8fd8b0">terre + repérage</text>
  </g>
  <g class="diff__mark diff__mark--bad"><circle cx="206" cy="34" r="13" fill="#e0553f"/>
    <path d="M201 29 l10 10 M211 29 l-10 10" stroke="#fff" stroke-width="2.6" stroke-linecap="round"/></g>
  <g class="diff__mark diff__mark--good"><circle cx="424" cy="34" r="13" fill="#37d67a"/>
    <path d="M418 34 l4 5 8-10" stroke="#08111d" stroke-width="2.8" fill="none" stroke-linecap="round"/></g>
</svg>'''


def svg_charge():
    return '''<svg viewBox="0 0 440 260" role="img" aria-label="Borne de recharge 3,7 kW et niveau de batterie du véhicule">
  <rect class="chg__case" x="34" y="40" width="86" height="140" rx="12"/>
  <rect class="chg__screen" x="48" y="56" width="58" height="42" rx="5"/>
  <path d="M77 66 v9 l-7 11 h6 l-4 12" stroke="#5ad0ff" stroke-width="2.2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
  <circle class="chg__led" cx="104" cy="152" r="5.5"/>
  <text class="demo__mono" x="77" y="172" text-anchor="middle">3,7 kW</text>
  <path d="M120 116 C176 116 168 196 214 196" stroke="#6b8299" stroke-width="6" fill="none" stroke-linecap="round"/>
  <rect x="214" y="182" width="28" height="28" rx="6" fill="#33506e"/>
  <path d="M222 182 v-7 M234 182 v-7" stroke="#8fa6bc" stroke-width="3" stroke-linecap="round"/>
  <rect x="262" y="96" width="150" height="88" rx="12" fill="none" stroke="rgba(255,255,255,.22)" stroke-width="3"/>
  <rect x="412" y="122" width="8" height="36" rx="3" fill="rgba(255,255,255,.22)"/>
  <rect class="chg__fill" x="268" y="102" width="138" height="76" rx="8"/>
  <text class="demo__temp" data-badge x="337" y="152" text-anchor="middle">3,7</text>
  <text class="demo__lbl" x="337" y="212" text-anchor="middle">≈ 22 km gagnés par heure</text>
</svg>'''


def svg_lumiere():
    return '''<svg viewBox="0 0 440 280" role="img" aria-label="Séjour éclairé par une suspension, plan de travail et applique extérieure">
  <path d="M0 26 H440" stroke="#31506e" stroke-width="2"/>
  <path d="M190 26 V58" stroke="#8fa6bc" stroke-width="2"/>
  <polygon class="lum__shade" points="158,58 222,58 210,86 170,86"/>
  <polygon class="lum__cone" points="172,86 208,86 330,232 50,232"/>
  <ellipse class="lum__pool" cx="190" cy="232" rx="96" ry="13"/>
  <path d="M0 232 H440" stroke="#31506e" stroke-width="2"/>
  <rect x="66" y="170" width="126" height="30" rx="7" fill="#22394f"/>
  <rect x="66" y="196" width="126" height="34" rx="7" fill="#1b3048"/>
  <rect x="248" y="204" width="80" height="9" rx="4" fill="#2a425d"/>
  <path d="M254 213 v19 M322 213 v19" stroke="#2a425d" stroke-width="4"/>
  <rect class="lum__ext" x="368" y="118" width="12" height="30" rx="4" fill="#cfe3ff"/>
  <circle class="lum__extglow" cx="374" cy="150" r="30" fill="#cfe3ff"/>
  <path d="M368 156 v76" stroke="#31506e" stroke-width="2"/>
  <circle cx="374" cy="98" r="3" fill="#8fa6bc"/>
  <path d="M358 108 q16 12 32 0" stroke="#8fa6bc" stroke-width="2" fill="none" stroke-dasharray="3 4"/>
</svg>'''


def svg_diag():
    return '''<svg viewBox="0 0 440 280" role="img" aria-label="Multimètre en contrôle sur une prise, avec les étapes de recherche de panne">
  <rect class="dg__case" x="30" y="36" width="132" height="200" rx="14"/>
  <rect class="dg__screen" x="46" y="54" width="100" height="58" rx="6"/>
  <text class="demo__temp" data-badge x="96" y="94" text-anchor="middle">0 V</text>
  <circle cx="96" cy="140" r="19" fill="#16273c" stroke="#8fa6bc" stroke-width="2"/>
  <path d="M96 140 L108 128" stroke="#ffb454" stroke-width="2.6" stroke-linecap="round"/>
  <path d="M86 232 C130 268 250 252 300 198" class="dg__lead dg__lead--live"/>
  <path d="M112 232 C160 274 262 262 310 210" class="dg__lead"/>
  <circle class="dg__probe" cx="300" cy="198" r="4"/><circle class="dg__probe" cx="310" cy="210" r="4"/>
  <rect x="284" y="146" width="82" height="82" rx="9" fill="#16273c" stroke="#8fa6bc" stroke-width="2"/>
  <circle cx="308" cy="176" r="4.5" fill="#8fa6bc"/><circle cx="342" cy="176" r="4.5" fill="#8fa6bc"/>
  <path d="M325 196 v10" stroke="#8fa6bc" stroke-width="2"/>
  <g class="dg__row" data-r="1"><circle cx="196" cy="62" r="4" fill="#e0553f"/><text class="demo__lbl" x="208" y="66">Arrivée générale</text></g>
  <g class="dg__row" data-r="2"><circle cx="196" cy="90" r="4" fill="#ffb454"/><text class="demo__lbl" x="208" y="94">Différentiel 30 mA</text></g>
  <g class="dg__row" data-r="3"><circle cx="196" cy="118" r="4" fill="#37d67a"/><text class="demo__lbl" x="208" y="122">Circuit et prises</text></g>
</svg>'''


DEMOS = {
    "tableau": svg_tableau,
    "diff": svg_diff,
    "charge": svg_charge,
    "lumiere": svg_lumiere,
    "diag": svg_diag,
}


# ---------------------------------------------------------------- pages
PAGES = [
    {
        "slug": "electricite",
        "demo": "tableau",
        "initial": "normal",
        "h2": "Ce qui se passe quand un circuit déclenche",
        "intro": "Un exemple simple, avec trois circuits et un différentiel 30 mA. Cliquez sur une situation pour voir ce que fait la protection.",
        "hint": "Démonstration : le comportement décrit correspond au principe d’une protection bien réglée, pas à une mesure sur votre installation.",
        "scenes": [("normal", "Tout fonctionne"), ("surcharge", "Trop d’appareils"),
                   ("defaut", "Défaut d’isolement"), ("remise", "Remise en service")],
        "chips": ["Prises et interrupteurs", "Luminaires", "Circuits spécialisés", "Petits travaux"],
        "caption": "Trois circuits, un différentiel : chaque protection a son rôle",
    },
    {
        "slug": "tableau-electrique",
        "demo": "diff",
        "initial": "avant",
        "h2": "Ce qui change entre un tableau ancien et un tableau protégé",
        "intro": "Les deux tableaux ci-dessous ne protègent pas de la même façon. Cliquez pour comparer ce qui est en place de chaque côté.",
        "hint": "Maquette de principe : l’état réel de votre tableau se constate sur place, il n’est pas déduit de cette image.",
        "scenes": [("avant", "Tableau ancien"), ("apres", "Après remplacement")],
        "chips": ["Remplacement", "Différentiels 30 mA", "Repérage des circuits", "Réserve d’extension"],
        "caption": "Porte-fusibles d’un côté, différentiels et repérage de l’autre",
    },
    {
        "slug": "recharge-electrique",
        "demo": "charge",
        "initial": "demarrage",
        "h2": "Ce que donne une recharge en monophasé 3,7 kW",
        "intro": "Un circuit dédié en 16 A, une protection adaptée au véhicule, et une recharge qui se cale sur vos heures creuses.",
        "hint": "Ordres de grandeur pour un véhicule courant ; l’autonomie réellement gagnée dépend du modèle et de la consommation.",
        "scenes": [("demarrage", "Démarrage"), ("creuses", "Heures creuses"), ("pleine", "Fin de charge")],
        "chips": ["Monophasé 3,7 kW", "Prise renforcée 16 A", "Protection type A", "Départ différé"],
        "caption": "Borne 3,7 kW, câble et niveau de charge du véhicule",
    },
    {
        "slug": "eclairage",
        "demo": "lumiere",
        "initial": "chaud",
        "h2": "La même pièce, trois températures de couleur",
        "intro": "Le rendu d’un luminaire dépend autant de sa température de couleur que de sa puissance. Cliquez pour comparer.",
        "hint": "Rendu indicatif : la perception dépend des murs, du mobilier et de la teinte réelle des luminaires choisis.",
        "scenes": [("chaud", "Séjour 2700 K"), ("neutre", "Cuisine 4000 K"), ("exterieur", "Extérieur détection")],
        "chips": ["Ambiances", "Spots et rails", "Extérieur", "Détection de passage"],
        "caption": "Suspension, plan de travail et applique commandée par détection",
    },
    {
        "slug": "depannage-electrique",
        "demo": "diag",
        "initial": "totale",
        "h2": "Trois pannes, trois endroits à contrôler",
        "intro": "La mesure au tableau dit déjà beaucoup : tension présente ou non, protection déclenchée ou non. Cliquez sur une situation.",
        "hint": "Principe de recherche de panne ; aucune intervention sur une installation sous tension n’est réalisée sans consignation.",
        "scenes": [("totale", "Coupure totale"), ("diff", "Ça disjoncte"), ("prise", "Prise morte")],
        "chips": ["Coupures", "Disjonctions", "Prises mortes", "Recherche de défaut"],
        "caption": "Multimètre, prise de contrôle et étapes de localisation",
    },
    {
        "slug": "renovation-electrique",
        "demo": "diff",
        "initial": "avant",
        "h2": "Ce qu’un logement ancien n’a pas, et ce qu’on met à la place",
        "intro": "Avant de chiffrer une rénovation, on regarde ce qui manque : protections, terre, repérage, réserve pour la suite.",
        "hint": "Maquette de principe : l’état de votre installation se constate sur place.",
        "scenes": [("avant", "Logement ancien"), ("apres", "Après rénovation")],
        "chips": ["Logement ancien", "Mise en sécurité", "Cuisine", "Extension"],
        "caption": "Installation d’origine et installation reprise, côte à côte",
    },
]


def build(page):
    src = (ROOT / (page["slug"] + ".html")).read_text(encoding="utf-8")
    head_end = src.index("</head>")
    head = src[:head_end]
    shell_start = src.index("<body>")
    main_open = src.index("<main")
    main_open_end = src.index(">", main_open) + 1
    shell = src[shell_start:main_open_end]
    tail = src[src.index("</main>"):]

    # hero d'origine (h1 + lead réutilisés tels quels)
    hero_start = src.index("<section", main_open)
    hero_end = src.index("</section>", hero_start) + len("</section>")
    hero = src[hero_start:hero_end]
    h1 = re.search(r"<h1>(.*?)</h1>", hero, re.S).group(1).strip()
    lead = re.search(r'<p class="lead">(.*?)</p>', hero, re.S).group(1).strip()
    devis = re.search(r'<a class="btn" href="([^"]+)"', hero)
    devis_href = devis.group(1) if devis else "index.html#contact"
    tel = re.search(r'<a href="(tel:[^"]*)">([^<]+)</a>', src)   # lien du pied de page
    tel_href, tel_text = (tel.group(1), tel.group(2).strip()) if tel else ("tel:", "06 00 00 00 00")

    rest = src[hero_end:src.index("</main>")]          # sections existantes, intactes
    demo_svg = DEMOS[page["demo"]]()
    scenes = "".join(
        f'<button type="button" data-scene="{k}"{" aria-pressed=\"true\"" if k == page["initial"] else ""}>{lbl}</button>'
        for k, lbl in page["scenes"])
    chips = "".join(f"<span>{c}</span>" for c in page["chips"])

    # en-tête : titre d'aperçu + noindex + feuille de style de la démo
    head = re.sub(r"<title>.*?</title>", f'<title>Aperçu — {re.sub("<[^>]+>", "", h1)} | UNGÉLEC</title>', head, count=1, flags=re.S)
    head += '<meta name="robots" content="noindex,nofollow"><link rel="stylesheet" href="assets/service-live.css">\n</head>' 

    body = []
    body.append(shell)
    body.append(f'''<div class="wrap return-nav"><a class="return-home" href="index.html#accueil">← Retour à l’accueil</a><a href="services.html">Toutes les prestations</a></div>
<section class="svc-hero svc-hero--split">
<div class="wrap svc-hero__inner">
  <div class="svc-hero__copy">
    <p class="eyebrow">UNGÉLEC · Malafretaz et Bresse</p>
    <h1>{h1}</h1>
    <p class="lead">{lead}</p>
    <div class="actions"><a class="btn" href="{devis_href}">Demander un devis gratuit</a><a class="btn outline" href="{tel_href}">{tel_text}</a></div>
    <div class="svc-chips">{chips}</div>
  </div>
  <figure class="svc-hero__card">{demo_svg}<figcaption>{page["caption"]}</figcaption></figure>
</div>
</section>

<section class="section"><div class="wrap stack">
<h2 class="svc-reveal">{page["h2"]}</h2>
<p>{page["intro"]}</p>
<div class="demo" data-demo="{page["demo"]}" data-state="{page["initial"]}" data-initial="{page["initial"]}">
  <div class="demo__stage">{demo_svg}</div>
  <div class="demo__panel">
    <p class="demo__hint">{page["hint"]}</p>
    <div class="demo__scenes" role="group" aria-label="Choisir une situation">
      {scenes}
    </div>
    <p class="demo__readout"><b data-readout>—</b><span data-scene-text></span></p>
    <ul class="demo__list" data-scene-list></ul>
    <p class="demo__hint">Même principe pour chaque intervention : d’abord comprendre, ensuite proposer.</p>
  </div>
</div>
</div></section>
''')
    body.append(rest)
    body.append(f'''</main><div class="svc-mobilebar"><a class="btn" href="{tel_href}">Appeler</a><a class="btn dark" href="{devis_href}">Devis gratuit</a></div>''')
    body.append(tail[len("</main>"):])
    out = head + "".join(body)
    if "service-live.js" not in out:
        out = out.replace("</body>", '<script src="assets/service-live.js" defer></script></body>')
    path = ROOT / (page["slug"] + "-preview.html")
    path.write_text(out, encoding="utf-8")
    return path, len(out)


try:
    from _demos_v2 import DEMOS as _DEMOS_V2
    DEMOS.update(_DEMOS_V2)
except Exception as e:  # repli sur les visuels v1
    print("v2 indisponible:", e)


if __name__ == "__main__":
    for p in PAGES:
        path, n = build(p)
        print(f"{path.name:34} {n:>7} chars")
