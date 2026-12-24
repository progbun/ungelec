# -*- coding: utf-8 -*-
"""UNGÉLEC — visuels v2 des démos (SVG dessinés, dégradés + animations CSS).

Chaque fonction renvoie un SVG complet ; le jeton @U@ est remplacé par un
identifiant unique pour éviter les collisions d'id quand le SVG est répété
dans la page (carte du hero + bloc démo).
"""
import itertools

_UID = itertools.count(1)


def _u():
    return "u%d" % next(_UID)


def _finish(svg):
    return svg.replace("@U@", _u())


# ------------------------------------------------------------------ 1. tableau
def svg_tableau():
    brk = []
    labels = {"ecl": ("E1", "E2", "E3"), "prises": ("P1", "P2", "P3"), "chauffe": ("C1", "C2", "C3")}
    for cls, y in (("ecl", 72), ("prises", 144), ("chauffe", 216)):
        for i, x in enumerate((32, 80, 128)):
            brk.append(f'''<g class="tbl__brk tbl--{cls}">
      <rect class="tbl__body" x="{x}" y="{y}" width="40" height="40" rx="6" fill="url(#mt@U@)" stroke="rgba(255,255,255,.13)"/>
      <rect class="tbl__win" x="{x+4}" y="{y+4}" width="32" height="17" rx="3" fill="rgba(4,10,18,.45)"/>
      <rect class="tbl__lever" x="{x+7}" y="{y+7}" width="13" height="11" rx="2.5" fill="#dff0ff"/>
      <circle class="tbl__led" cx="{x+30}" cy="{y+12}" r="2.8" fill="#37d67a"/>
      <text class="tbl__lbl" x="{x+20}" y="{y+35}" text-anchor="middle">{labels[cls][i]}</text>
    </g>''')
    return _finish(f'''<svg class="demo__stage" viewBox="0 0 440 320" role="img" aria-label="Tableau électrique : trois circuits protégés et un différentiel 30 mA">
<defs>
  <linearGradient id="bd@U@" x1="0" y1="0" x2=".55" y2="1">
    <stop offset="0" stop-color="#274766"/><stop offset="1" stop-color="#12212f"/>
  </linearGradient>
  <linearGradient id="mt@U@" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#6b97bd"/><stop offset="1" stop-color="#2a4a68"/>
  </linearGradient>
  <radialGradient id="gl@U@" cx=".5" cy=".5" r=".5">
    <stop offset="0" stop-color="#ffe6b4" stop-opacity=".75"/>
    <stop offset=".5" stop-color="#ffcf87" stop-opacity=".24"/>
    <stop offset="1" stop-color="#ffcf87" stop-opacity="0"/>
  </radialGradient>
  <filter id="sh@U@" x="-40%" y="-40%" width="180%" height="200%">
    <feDropShadow dx="0" dy="8" stdDeviation="9" flood-color="#03070c" flood-opacity=".65"/>
  </filter>
</defs>
<g filter="url(#sh@U@)"><rect x="16" y="14" width="196" height="292" rx="16" fill="url(#bd@U@)" stroke="rgba(255,255,255,.09)" stroke-width="1.5"/></g>
<g fill="rgba(255,255,255,.18)">
  <circle cx="28" cy="26" r="2"/><circle cx="200" cy="26" r="2"/><circle cx="28" cy="294" r="2"/><circle cx="200" cy="294" r="2"/>
</g>
<text class="art__cap" x="32" y="46">TABLEAU</text>
<text class="art__mono" x="192" y="46" text-anchor="end">230 V</text>
<rect x="30" y="55" width="168" height="1.5" rx="1" fill="rgba(255,255,255,.1)"/>
{''.join(brk)}
<g class="tbl__diff">
  <rect class="tbl__diffbody" x="32" y="264" width="118" height="34" rx="6" fill="url(#mt@U@)" stroke="rgba(255,255,255,.13)"/>
  <rect class="difftbl__lever" x="38" y="272" width="16" height="12" rx="2.5" fill="#dff0ff"/>
  <text class="tbl__lbl" x="96" y="285" text-anchor="middle">30 mA</text>
  <circle class="tbl__difftest" cx="140" cy="281" r="4" fill="rgba(4,10,18,.5)" stroke="rgba(255,255,255,.25)"/>
</g>

<g class="tbl__wires">
  <path class="tbl__wire" d="M212 92 H284"/>
  <path class="tbl__wire" d="M212 164 H266"/>
  <path class="tbl__wire" d="M212 236 H266"/>
  <path class="tbl__live wire__live--ecl" d="M212 92 C240 92 244 92 262 92"/>
  <path class="tbl__live wire__live--prises" d="M212 164 C240 164 244 164 262 164"/>
  <path class="tbl__live wire__live--chauffe" d="M212 236 C240 236 244 236 262 236"/>
</g>

<g class="tbl__zone tbl--ecl">
  <circle class="tbl__halo" cx="300" cy="96" r="44" fill="url(#gl@U@)"/>
  <rect x="294" y="44" width="12" height="5" rx="2" fill="#4a6d8f"/>
  <path d="M300 49 V72" stroke="#4a6d8f" stroke-width="2"/>
  <polygon points="284,72 316,72 308,87 292,87" fill="#33506e" stroke="rgba(255,255,255,.16)"/>
  <ellipse class="tbl__bulb" cx="300" cy="88" rx="17" ry="4.6" fill="#fff3d6"/>
  <ellipse cx="300" cy="88" rx="26" ry="9" fill="url(#gl@U@)" opacity=".8"/>
  <text class="art__lbl" x="300" y="126" text-anchor="middle">ÉCLAIRAGE</text>
</g>
<g class="tbl__zone tbl--prises">
  <rect x="268" y="138" width="64" height="52" rx="9" fill="#1b3149" stroke="#4a6d8f" stroke-width="1.6"/>
  <rect x="274" y="144" width="52" height="40" rx="6" fill="#122234"/>
  <circle class="tbl__hole" cx="288" cy="162" r="4.6" fill="#0a1420" stroke="#5d80a2"/>
  <circle class="tbl__hole" cx="312" cy="162" r="4.6" fill="#0a1420" stroke="#5d80a2"/>
  <path d="M300 174 v8" stroke="#5d80a2" stroke-width="2.2" stroke-linecap="round"/>
  <text class="art__lbl" x="300" y="208" text-anchor="middle">PRISES</text>
</g>
<g class="tbl__zone tbl--chauffe">
  <rect x="268" y="210" width="64" height="54" rx="9" fill="#1b3149" stroke="#4a6d8f" stroke-width="1.6"/>
  <circle cx="300" cy="228" r="8" fill="none" stroke="#5ad0ff" stroke-width="2"/>
  <path d="M300 223 v5 l3 2" stroke="#5ad0ff" stroke-width="1.7" stroke-linecap="round"/>
  <path class="tbl__coil" d="M278 248 q6-8 12 0 t12 0 t12 0" stroke="#ffb454" stroke-width="2.6" fill="none" stroke-linecap="round"/>
  <text class="art__lbl" x="300" y="284" text-anchor="middle">CHAUFFE-EAU</text>
</g>

<g class="tbl__links" stroke="rgba(255,255,255,.1)" stroke-width="1.5">
  <path d="M384 92 H396"/><path d="M356 164 H396"/><path d="M356 236 H396"/>
</g>
<g class="tbl__stats">
  <circle class="tbl__stat tbl--ecl" cx="404" cy="92" r="7"/>
  <circle class="tbl__stat tbl--prises" cx="404" cy="164" r="7"/>
  <circle class="tbl__stat tbl--chauffe" cx="404" cy="236" r="7"/>
</g>

<g class="tbl__alarm" transform="translate(404 40)">
  <circle class="alarm__ring" r="16" fill="none" stroke="#e0553f" stroke-width="2"/>
  <circle r="12" fill="#e0553f"/>
  <path d="M0 -6 v7 M0 5.5 v1.8" stroke="#fff" stroke-width="2.6" stroke-linecap="round"/>
</g>
<g class="tbl__ok" transform="translate(404 40)">
  <circle class="ok__ring" r="16" fill="none" stroke="#37d67a" stroke-width="2"/>
  <circle r="12" fill="#37d67a"/>
  <path d="M-5 0 l3.6 4 7-9" stroke="#04120a" stroke-width="2.8" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
</g>
</svg>''')


# ------------------------------------------------------------------ 2. avant/après
def svg_diff():
    return _finish('''<svg class="demo__stage" viewBox="0 0 440 300" role="img" aria-label="Comparaison d’un tableau ancien et d’un tableau protégé par différentiels 30 mA">
<defs>
  <linearGradient id="old@U@" x1="0" y1="0" x2=".4" y2="1">
    <stop offset="0" stop-color="#8d6c3d"/><stop offset="1" stop-color="#5f451f"/>
  </linearGradient>
  <linearGradient id="new@U@" x1="0" y1="0" x2=".4" y2="1">
    <stop offset="0" stop-color="#24425f"/><stop offset="1" stop-color="#11202e"/>
  </linearGradient>
  <linearGradient id="porc@U@" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#f0e6d4"/><stop offset="1" stop-color="#c9b79a"/>
  </linearGradient>
  <linearGradient id="mt@U@" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#6b97bd"/><stop offset="1" stop-color="#2a4a68"/>
  </linearGradient>
  <filter id="sh@U@" x="-40%" y="-40%" width="180%" height="200%">
    <feDropShadow dx="0" dy="7" stdDeviation="8" flood-color="#03070c" flood-opacity=".6"/>
  </filter>
</defs>

<text class="art__cap" x="18" y="34">VERS 1975</text>
<text class="art__cap" x="236" y="34">NF C 15-100</text>

<g filter="url(#sh@U@)">
  <rect x="14" y="44" width="198" height="242" rx="12" fill="url(#old@U@)" stroke="rgba(0,0,0,.35)"/>
  <rect x="228" y="44" width="198" height="242" rx="12" fill="url(#new@U@)" stroke="rgba(255,255,255,.09)"/>
</g>
<g opacity=".18" stroke="#3b2c14" stroke-width="1">
  <path d="M14 96 H212 M14 150 H212 M14 204 H212 M14 258 H212"/>
</g>

<!-- ancien : porte-fusibles porcelaine -->
<g class="diff__old-art">
  <g>
    <rect x="30" y="66" width="30" height="46" rx="7" fill="url(#porc@U@)"/>
    <rect x="28" y="73" width="34" height="8" rx="3" fill="#b9b6ac"/>
    <circle cx="45" cy="99" r="2.6" fill="#9a8259"/>
  </g>
  <g>
    <rect x="76" y="66" width="30" height="46" rx="7" fill="url(#porc@U@)"/>
    <rect x="74" y="73" width="34" height="8" rx="3" fill="#b9b6ac"/>
    <circle cx="91" cy="99" r="2.6" fill="#9a8259"/>
  </g>
  <g>
    <rect x="122" y="66" width="30" height="46" rx="7" fill="url(#porc@U@)"/>
    <rect x="120" y="73" width="34" height="8" rx="3" fill="#b9b6ac"/>
    <circle cx="137" cy="99" r="2.6" fill="#9a8259"/>
  </g>
  <g>
    <rect x="168" y="66" width="30" height="46" rx="7" fill="url(#porc@U@)"/>
    <rect x="166" y="73" width="34" height="8" rx="3" fill="#b9b6ac"/>
    <circle cx="183" cy="99" r="2.6" fill="#9a8259"/>
  </g>
  <path d="M30 132 H196" stroke="#4a3617" stroke-width="3" stroke-linecap="round"/>
  <path d="M30 132 c14 18 30 -14 44 4 c14 16 30 -14 44 4 c14 16 30 -14 44 4" stroke="#5d451f" stroke-width="2.4" fill="none"/>
  <path d="M46 156 v34 l-10 16" stroke="#c8b89b" stroke-width="2.6" fill="none" stroke-linecap="round"/>
  <path d="M92 156 v44" stroke="#c8b89b" stroke-width="2.6" stroke-linecap="round"/>
  <path d="M140 156 v30 l12 18" stroke="#c8b89b" stroke-width="2.6" fill="none" stroke-linecap="round"/>
  <rect x="30" y="232" width="166" height="34" rx="6" fill="rgba(0,0,0,.28)"/>
  <text class="art__lbl" x="40" y="254" style="fill:#cbb896">ni terre, ni repérage</text>
</g>

<!-- nouveau : disjoncteurs + différentiel -->
<g class="diff__new-art">
  <g class="grid-brk">
    <rect x="242" y="64" width="26" height="28" rx="4" fill="url(#mt@U@)"/><rect x="246" y="69" width="18" height="9" rx="2" fill="#dff0ff"/>
    <rect x="274" y="64" width="26" height="28" rx="4" fill="url(#mt@U@)"/><rect x="278" y="69" width="18" height="9" rx="2" fill="#dff0ff"/>
    <rect x="306" y="64" width="26" height="28" rx="4" fill="url(#mt@U@)"/><rect x="310" y="69" width="18" height="9" rx="2" fill="#dff0ff"/>
    <rect x="338" y="64" width="26" height="28" rx="4" fill="url(#mt@U@)"/><rect x="342" y="69" width="18" height="9" rx="2" fill="#dff0ff"/>
    <rect x="370" y="64" width="26" height="28" rx="4" fill="url(#mt@U@)"/><rect x="374" y="69" width="18" height="9" rx="2" fill="#dff0ff"/>
    <rect x="242" y="100" width="26" height="28" rx="4" fill="url(#mt@U@)"/><rect x="246" y="105" width="18" height="9" rx="2" fill="#dff0ff"/>
    <rect x="274" y="100" width="26" height="28" rx="4" fill="url(#mt@U@)"/><rect x="278" y="105" width="18" height="9" rx="2" fill="#dff0ff"/>
    <rect x="306" y="100" width="26" height="28" rx="4" fill="url(#mt@U@)"/><rect x="310" y="105" width="18" height="9" rx="2" fill="#dff0ff"/>
    <rect x="338" y="100" width="26" height="28" rx="4" fill="url(#mt@U@)"/><rect x="342" y="105" width="18" height="9" rx="2" fill="#dff0ff"/>
    <rect x="370" y="100" width="26" height="28" rx="4" fill="url(#mt@U@)"/><rect x="374" y="105" width="18" height="9" rx="2" fill="#dff0ff"/>
  </g>
  <rect x="242" y="140" width="154" height="34" rx="6" fill="#2f6f8f" stroke="rgba(255,255,255,.14)"/>
  <rect x="248" y="147" width="16" height="11" rx="2.5" fill="#dff0ff"/>
  <text class="art__lbl" x="272" y="162" style="fill:#eaf5ff">différentiel 30 mA</text>
  <circle cx="380" cy="157" r="5" fill="rgba(4,10,18,.45)" stroke="rgba(255,255,255,.3)"/>
  <g>
    <rect x="242" y="188" width="154" height="10" rx="5" fill="#2f7a56"/>
    <circle cx="250" cy="193" r="3" fill="#8ce0b0"/>
    <text class="art__lbl" x="242" y="216" style="fill:#8fd8b0">barre de terre + repérage</text>
    <g>
      <circle cx="244" cy="232" r="4" fill="#e0553f"/><circle cx="260" cy="232" r="4" fill="#4da3d0"/>
      <circle cx="276" cy="232" r="4" fill="#ffb454"/><circle cx="292" cy="232" r="4" fill="#37d67a"/>
      <text class="art__lbl" x="244" y="252">4 circuits repérés</text>
    </g>
  </g>
</g>

<!-- marqueurs -->
<g class="diff__mark diff__mark--bad" transform="translate(196 26)">
  <circle r="11" fill="#e0553f"/><path d="M-4 -4 l8 8 M4 -4 l-8 8" stroke="#fff" stroke-width="2.4" stroke-linecap="round"/>
</g>
<g class="diff__mark diff__mark--good" transform="translate(412 26)">
  <circle r="11" fill="#37d67a"/><path d="M-4.5 0 l3.6 4 6.4-8" stroke="#04120a" stroke-width="2.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
</g>

<g class="diff__arrow">
  <path d="M216 168 h6" stroke="#5d80a2" stroke-width="2" stroke-linecap="round"/>
  <path class="diff__arrow-flow" d="M204 168 H216" stroke="#5ad0ff" stroke-width="2.4" stroke-linecap="round" stroke-dasharray="4 8"/>
</g>
</svg>''')


# ------------------------------------------------------------------ 3. recharge
def svg_charge():
    cells = "".join(f'<rect class="chg__cell" x="{256+i*15}" y="69" width="11" height="20" rx="2.5"/>' for i in range(10))
    return _finish(f'''<svg class="demo__stage" viewBox="0 0 440 260" role="img" aria-label="Borne de recharge 3,7 kW, câble et batterie du véhicule">
<defs>
  <linearGradient id="case@U@" x1="0" y1="0" x2=".6" y2="1">
    <stop offset="0" stop-color="#2b4c6c"/><stop offset="1" stop-color="#12212f"/>
  </linearGradient>
  <linearGradient id="car@U@" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#2f5074"/><stop offset="1" stop-color="#16283c"/>
  </linearGradient>
  <linearGradient id="cell@U@" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#37d67a"/><stop offset="1" stop-color="#7ef0b0"/>
  </linearGradient>
  <filter id="sh@U@" x="-40%" y="-40%" width="180%" height="200%">
    <feDropShadow dx="0" dy="8" stdDeviation="9" flood-color="#03070c" flood-opacity=".6"/>
  </filter>
</defs>
<g filter="url(#sh@U@)"><rect x="24" y="40" width="90" height="166" rx="16" fill="url(#case@U@)" stroke="rgba(255,255,255,.12)"/></g>
<rect x="38" y="56" width="62" height="48" rx="7" fill="#08131f" stroke="rgba(90,208,255,.35)"/>
<path class="chg__bolt" d="M70 64 v11 l-8 13 h7 l-5 14" stroke="#5ad0ff" stroke-width="2.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
<circle class="chg__led" cx="69" cy="126" r="7"/>
<circle class="chg__led-halo" cx="69" cy="126" r="14" fill="none" stroke="#37d67a" stroke-width="2"/>
<text class="art__mono" x="69" y="152" text-anchor="middle">3,7 kW</text>
<text class="art__lbl" x="69" y="176" text-anchor="middle" style="fill:#7e97ae">16 A</text>

<path class="chg__cable" d="M114 140 C158 140 156 196 196 200" stroke="#42607c" stroke-width="9" fill="none" stroke-linecap="round"/>
<path class="chg__flow" d="M114 140 C158 140 156 196 196 200" stroke="#5ad0ff" stroke-width="3.4" fill="none" stroke-linecap="round" stroke-dasharray="7 16"/>
<rect x="192" y="188" width="26" height="24" rx="6" fill="#33506e" stroke="rgba(255,255,255,.18)"/>
<path d="M199 188 v-8 M211 188 v-8" stroke="#8fa6bc" stroke-width="3" stroke-linecap="round"/>

<g class="chg__car">
  <path d="M206 208 q0 -18 16 -22 l34 -30 q7 -7 20 -7 h56 q13 0 19 9 l15 23 q14 5 14 21 v6 q0 8 -8 8 H214 q-8 0 -8 -8 z" fill="url(#car@U@)" stroke="rgba(255,255,255,.14)" stroke-width="1.4"/>
  <path d="M266 152 h58 q9 0 13 7 l9 14 h-84 z" fill="#0e2032" opacity=".85"/>
  <circle cx="244" cy="212" r="15" fill="#0b1826" stroke="#5d80a2" stroke-width="2.5"/>
  <circle cx="244" cy="212" r="6" fill="#33506e"/>
  <circle cx="386" cy="212" r="15" fill="#0b1826" stroke="#5d80a2" stroke-width="2.5"/>
  <circle cx="386" cy="212" r="6" fill="#33506e"/>
</g>

<g class="chg__gauge">
  <rect x="248" y="58" width="166" height="42" rx="9" fill="rgba(4,10,18,.55)" stroke="rgba(255,255,255,.16)"/>
  {cells}
  <text class="chg__pct" data-badge x="424" y="46" text-anchor="end">30 %</text>
</g>
<text class="art__lbl" x="24" y="248" style="fill:#8fa6bc">≈ 22 km gagnés par heure de charge</text>
</svg>''')


# ------------------------------------------------------------------ 4. éclairage
def svg_lumiere():
    return _finish('''<svg class="demo__stage" viewBox="0 0 440 280" role="img" aria-label="Séjour éclairé par une suspension, plan de travail, applique extérieure à détection">
<defs>
  <radialGradient id="glow@U@" cx=".5" cy=".5" r=".5">
    <stop offset="0" stop-color="#ffe8bb" stop-opacity=".8"/>
    <stop offset=".45" stop-color="#ffd79a" stop-opacity=".26"/>
    <stop offset="1" stop-color="#ffd79a" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="cone@U@" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#ffe6bd" stop-opacity=".34"/>
    <stop offset="1" stop-color="#ffe6bd" stop-opacity=".02"/>
  </linearGradient>
  <linearGradient id="wall@U@" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#152c42"/><stop offset="1" stop-color="#0e1d2b"/>
  </linearGradient>
  <linearGradient id="metal@U@" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#7ea2c4"/><stop offset="1" stop-color="#33506e"/>
  </linearGradient>
  <radialGradient id="cool@U@" cx=".5" cy=".5" r=".5">
    <stop offset="0" stop-color="#e4f2ff" stop-opacity=".9"/>
    <stop offset=".45" stop-color="#cfe3ff" stop-opacity=".28"/>
    <stop offset="1" stop-color="#cfe3ff" stop-opacity="0"/>
  </radialGradient>
</defs>
<rect x="0" y="0" width="440" height="280" fill="url(#wall@U@)"/>
<path d="M0 30 H440" stroke="#2a4864" stroke-width="3"/>
<g class="lum__scene-interior">
  <path d="M190 30 V52" stroke="#4a6d8f" stroke-width="2"/>
  <polygon points="160,52 220,52 210,80 170,80" fill="url(#metal@U@)"/>
  <ellipse cx="190" cy="79" rx="20" ry="4" fill="#ffe8bb" opacity=".9"/>
  <circle class="lum__glowbig" cx="190" cy="86" r="72" fill="url(#glow@U@)"/>
  <polygon class="lum__cone" points="172,80 208,80 336,214 44,214" fill="url(#cone@U@)"/>
  <ellipse class="lum__pool" cx="190" cy="214" rx="86" ry="12" fill="#ffd79a" opacity=".16"/>
  <g class="lum__table">
    <rect x="60" y="150" width="132" height="12" rx="4" fill="#2a425d"/>
    <rect x="60" y="162" width="132" height="30" rx="4" fill="#1d3350"/>
    <path d="M74 192 v20 M178 192 v20" stroke="#1d3350" stroke-width="5"/>
    <path d="M166 137 h16 l-2.5 13 h-11 z" fill="#33506e"/>
    <path d="M182 141 q7 4 0 8" stroke="#33506e" stroke-width="2" fill="none"/>
  </g>
  <g class="lum__desk">
    <rect x="252" y="188" width="92" height="8" rx="3" fill="#2a425d"/>
    <rect x="252" y="196" width="92" height="18" rx="3" fill="#1d3350"/>
    <path d="M262 214 v18 M334 214 v18" stroke="#1d3350" stroke-width="4"/>
  </g>
</g>
<path d="M0 214 H440" stroke="#2a4864" stroke-width="3"/>
<g class="lum__ext">
  <rect x="392" y="96" width="14" height="34" rx="5" fill="#cfe3ff"/>
  <circle class="lum__extglow" cx="399" cy="113" r="58" fill="url(#cool@U@)"/>
  <path d="M392 134 v70" stroke="#2a4864" stroke-width="2"/>
  <path d="M406 106 q22 26 0 52" stroke="#5ad0ff" stroke-width="1.6" fill="none" stroke-dasharray="3 6" class="lum__detect"/>
  <text class="art__lbl" x="382" y="90" text-anchor="end" style="fill:#7e97ae">DÉTECTION</text>
</g>
<g class="lum__night">
  <circle cx="352" cy="52" r="34" fill="url(#cool@U@)" opacity=".45"/>
  <path d="M356 41 A12 12 0 1 0 356 63 A10 10 0 1 1 356 41 Z" fill="#eef5ff"/>
  <g fill="#dbe8f7" opacity=".65">
    <circle cx="300" cy="28" r="1.6"/><circle cx="326" cy="18" r="1.2"/>
    <circle cx="380" cy="30" r="1.7"/><circle cx="410" cy="58" r="1.3"/><circle cx="286" cy="52" r="1.2"/>
  </g>
</g>
</svg>''')


# ------------------------------------------------------------------ 5. dépannage
def svg_diag():
    return _finish('''<svg class="demo__stage" viewBox="0 0 440 280" role="img" aria-label="Multimètre en contrôle sur une prise, avec les étapes de recherche de panne">
<defs>
  <linearGradient id="mm@U@" x1="0" y1="0" x2=".5" y2="1">
    <stop offset="0" stop-color="#3a5b7c"/><stop offset="1" stop-color="#16283a"/>
  </linearGradient>
  <linearGradient id="lead@U@" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#e0553f"/><stop offset="1" stop-color="#b93d2c"/>
  </linearGradient>
  <filter id="sh@U@" x="-40%" y="-40%" width="180%" height="200%">
    <feDropShadow dx="0" dy="7" stdDeviation="8" flood-color="#03070c" flood-opacity=".6"/>
  </filter>
</defs>
<g filter="url(#sh@U@)"><rect x="26" y="34" width="138" height="212" rx="18" fill="url(#mm@U@)" stroke="rgba(255,255,255,.12)"/></g>
<rect x="40" y="50" width="110" height="62" rx="7" fill="#8fb79a" stroke="rgba(0,0,0,.25)"/>
<text class="dg__lcd" data-badge x="95" y="96" text-anchor="middle">0 V</text>
<g class="dg__knob">
  <circle cx="95" cy="146" r="24" fill="#12222f" stroke="#6b8fae" stroke-width="2"/>
  <path class="knob__ptr" d="M95 146 L95 126" stroke="#ffb454" stroke-width="3" stroke-linecap="round"/>
  <circle cx="95" cy="146" r="4" fill="#ffb454"/>
</g>
<g fill="#0c1826" stroke="rgba(255,255,255,.2)">
  <circle cx="52" cy="216" r="6"/><circle cx="76" cy="216" r="6"/><circle cx="100" cy="216" r="6"/><circle cx="124" cy="216" r="6"/>
</g>
<path class="dg__lead" d="M52 222 C90 262 186 268 258 186" stroke="url(#lead@U@)" stroke-width="4.5" fill="none" stroke-linecap="round"/>
<path class="dg__lead dg__lead--return" d="M76 222 C120 272 232 276 288 188" stroke="#3d6183" stroke-width="4.5" fill="none" stroke-linecap="round"/>


<g class="dg__socket">
  <rect x="236" y="150" width="74" height="66" rx="11" fill="#1b3149" stroke="#4a6d8f" stroke-width="1.6"/>
  <rect x="244" y="158" width="58" height="46" rx="7" fill="#122234"/>
  <circle cx="260" cy="174" r="5" fill="#0a1420" stroke="#5d80a2"/>
  <circle cx="286" cy="174" r="5" fill="#0a1420" stroke="#5d80a2"/>
  <path d="M273 186 v8" stroke="#5d80a2" stroke-width="2.2" stroke-linecap="round"/>
</g>
<circle class="dg__probe dg__probe--live" cx="260" cy="174" r="5"/>
<circle class="dg__probe dg__probe--n" cx="286" cy="174" r="5"/>

<g class="dg__steps">
  <g class="dg__row" data-r="1"><circle cx="338" cy="70" r="6" fill="#e0553f"/><text class="art__lbl" x="352" y="75">Arrivée</text>
    <rect x="336" y="84" width="2" height="18" fill="#2a4864"/></g>
  <g class="dg__row" data-r="2"><circle cx="338" cy="118" r="6" fill="#ffb454"/><text class="art__lbl" x="352" y="123">Différentiel</text>
    <rect x="336" y="132" width="2" height="18" fill="#2a4864"/></g>
  <g class="dg__row" data-r="3"><circle cx="338" cy="166" r="6" fill="#37d67a"/><text class="art__lbl" x="352" y="171">Circuit</text></g>
</g>
</svg>''')


DEMOS = {
    "tableau": svg_tableau,
    "diff": svg_diff,
    "charge": svg_charge,
    "lumiere": svg_lumiere,
    "diag": svg_diag,
}
