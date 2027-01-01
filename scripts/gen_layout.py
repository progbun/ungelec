"""Harmonise le header, le footer et le bloc JSON-LD #business des pages publiques.

Header/footer : source canonique unique, constantes HEADER / FOOTER (issue #94).
JSON-LD : source canonique unique, scripts/jsonld_business.py (site-new#41) ;
          le bloc https://ungelec.fr/#business est identique sur toutes les pages
          qui portent l'entite, et /carte/ recoit son JSON-LD minimal.
Usage :
    python scripts/gen_layout.py --check   # ne modifie rien, code retour 1 si ecart
    python scripts/gen_layout.py --apply    # reecrit header/footer et JSON-LD
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "scripts"))

from jsonld_business import carte_avec_jsonld, harmoniser_html  # noqa: E402

# Pages exclues : page carte NFC autonome (hors sitemap, sans header/footer).
EXCLUES = {"nfc.html", "google774b4583880205f7.html"}

# Navigation imposee : Accueil > Services > Tarifs > Contact > Zone > Realisations > FAQ > Espace Pro
HEADER = (
    '<header class="bar"><div class="wrap">'
    '<a class="brand" href="{home}" aria-label="UNGÉLEC, accueil">'
    '<img class="brand-mark" src="logo.svg" width="36" height="40" alt="">UNGÉLEC</a>'
    '<button type="button" class="btn outline nav-toggle" id="nav-toggle" aria-expanded="false"'
    ' aria-controls="main-nav">Menu</button>'
    '<nav class="nav" id="main-nav" aria-label="Navigation principale">'
    '<a href="{home}">Accueil</a><a href="{services}">Services</a><a href="{tarifs}">Tarifs</a>'
    '<a href="{contact}">Contact</a><a href="{zone}">Zone d’intervention</a>'
    '<a href="{realisations}">Réalisations</a><a href="{faq}">FAQ</a>'
    '<a href="pro-partenariats.html">Espace Pro</a>'
    '</nav>'
    '<a class="btn dark header-quote" href="{quote}">Demander un devis</a>'
    '</div></header>'
)

FOOTER = (
    '<footer class="footer"><div class="wrap">\n'
    '<div><strong>UNGÉLEC</strong><p>Bunly Ung · entrepreneur individuel<br>370 route du Costal,'
    ' 01340 Malafretaz<br>SIREN 824 533 103 · SIRET 824 533 103 00027</p><div class="footer-qr"><a href="/carte/" aria-label="Ouvrir ma carte de'
    ' visite numérique"><img src="/carte/qr.svg" width="112" height="112" alt="QR code vers la carte'
    ' de visite UNGÉLEC"></a><p><strong>Ajoutez-moi à vos contacts</strong><br>Scannez ce code pour'
    ' partager UNGÉLEC.</p></div></div>\n'
    '<div><strong>Contact</strong><p><a href="tel:+33681924029">06 81 92 40 29</a><br>'
    '<a href="mailto:contact@ungelec.fr">contact@ungelec.fr</a></p><p>Lun, mar, jeu, ven 8 h–19 h<br>'
    'Mer, sam 8 h–12 h</p>'
    '<a class="btn whatsapp" href="https://wa.me/33681924029"><svg class="ico" viewBox="0 0 24 24"'
    ' aria-hidden="true" focusable="false"><path fill="currentColor" d="M19.05 4.91A9.82 9.82 0 0 0'
    ' 12.04 2C6.58 2 2.13 6.45 2.13 11.91c0 1.75.46 3.45 1.32 4.95L2.05 22l5.25-1.38a9.9 9.9 0 0 0'
    ' 4.74 1.21h.01c5.46 0 9.91-4.45 9.91-9.91 0-2.65-1.03-5.14-2.91-7.01zm-7.01 15.24h-.01a8.2'
    ' 8.2 0 0 1-4.19-1.15l-.3-.18-3.12.82.83-3.04-.2-.31a8.19 8.19 0 0 1-1.26-4.38c0-4.54'
    ' 3.7-8.23 8.24-8.23 2.2 0 4.27.86 5.82 2.42a8.18 8.18 0 0 1 2.41 5.82c0 4.54-3.69 8.23-8.22'
    ' 8.23zm4.52-6.16c-.25-.12-1.47-.72-1.69-.81-.23-.08-.39-.12-.56.12-.17.25-.64.81-.79.97-.15.17'
    '-.29.19-.54.06-.25-.12-1.05-.39-1.99-1.23-.74-.66-1.23-1.47-1.38-1.72-.14-.25-.02-.38.11-.51'
    '.11-.11.25-.29.37-.43.12-.14.17-.25.25-.41.08-.17.04-.31-.02-.43-.06-.12-.56-1.34-.76-1.84'
    '-.2-.48-.4-.42-.56-.43h-.48c-.17 0-.43.06-.66.31-.22.25-.86.85-.86 2.07 0 1.22.89 2.4'
    ' 1.01 2.56.12.17 1.75 2.67 4.23 3.74.59.25 1.05.4 1.41.51.59.19 1.13.16 1.56.1.48-.07'
    ' 1.47-.6 1.67-1.18.21-.58.21-1.07.15-1.18-.06-.1-.23-.16-.48-.29z"/></svg>WhatsApp</a> '
    '<a class="btn facebook" href="https://www.facebook.com/people/Ung%C3%A9lec/61596509217699/"'
    ' rel="noopener"><svg class="ico" viewBox="0 0 24 24" aria-hidden="true" focusable="false">'
    '<path fill="currentColor" d="M22 12c0-5.52-4.48-10-10-10S2 6.48 2 12c0 4.99 3.66 9.13 8.44'
    ' 9.88v-6.99H7.9V12h2.54V9.8c0-2.51 1.49-3.89 3.77-3.89 1.09 0 2.23.19 2.23.19v2.46h-1.26'
    'c-1.24 0-1.63.77-1.63 1.56V12h2.78l-.44 2.89h-2.34v6.99C18.34 21.13 22 16.99 22 12z"/>'
    '</svg>Page Facebook</a></div>\n'
    '<div class="footer-info"><strong>Informations</strong><nav aria-label="Informations et pages'
    ' détaillées"><a href="pro-partenariats.html">Espace Pro &amp; Partenariats</a>'
    '<a href="services.html">Prestations détaillées</a><a href="zone.html">Zone et déplacements</a>'
    '<a href="realisations.html">Galerie des réalisations</a><a href="faq.html">Questions'
    ' fréquentes</a><a href="conseils.html">Conseils pratiques</a>'
    '<a href="contact.html">Contact</a><a href="tarifs.html">Tarifs détaillés</a>'
    '<a href="avis.html">Avis clients</a><a href="mentions-legales.html">Mentions légales</a>'
    '<a href="politique-confidentialite.html">Confidentialité</a></nav>'
    '<a class="footer-home" href="{home}">← Retour à l’accueil</a></div>\n'
    '</div></footer>'
)

# Etat actif : une ancre de nav par page (seule variation autorisee du header).
ACTIF = {
    "services.html": "Services",
    "tarifs.html": "Tarifs",
    "contact.html": "Contact",
    "zone.html": "Zone d’intervention",
    "realisations.html": "Réalisations",
    "faq.html": "FAQ",
    "pro-partenariats.html": "Espace Pro",
}


# Variantes "page secondaire" (hors accueil) : utilisees par scripts/partials.py.
HEADER_SECONDAIRE = HEADER.format(
    home="/#accueil", services="/services.html", tarifs="/tarifs.html",
    contact="/contact.html", zone="/zone.html",
    realisations="/realisations.html", faq="/faq.html", quote="/#contact")
FOOTER_SECONDAIRE = FOOTER.format(home="/#accueil")


def header_pour(page: str) -> str:
    if page == "index.html":
        liens = {k: v for k, v in {
            "home": "#accueil", "services": "#services", "tarifs": "#tarifs",
            "contact": "#contact", "zone": "#zone", "realisations": "#realisations",
            "faq": "#faq"}.items()}
    else:
        liens = {k: "/#" + k for k in
                 ("accueil", "services", "tarifs", "contact", "zone", "realisations", "faq")}
        liens = {"home": liens["accueil"], "services": liens["services"], "tarifs": liens["tarifs"],
                 "contact": liens["contact"], "zone": liens["zone"],
                 "realisations": liens["realisations"], "faq": liens["faq"]}
    liens.update({k: "/" + k + ".html" for k in ("services", "tarifs", "contact", "zone", "realisations", "faq")})
    liens["quote"] = "#contact" if page == "index.html" else "/#contact"
    html = HEADER.format(**liens)
    actif = ACTIF.get(page)
    if actif:
        html = html.replace('>%s</a>' % actif, ' aria-current="page">%s</a>' % actif, 1)
    return html


def footer_pour(page: str) -> str:
    home = "#accueil" if page == "index.html" else "/#accueil"
    return FOOTER.format(home=home)


def remplacer(html: str, balise: str, nouveau: str) -> tuple[str, bool]:
    motif = re.compile(r"<%s\b.*?</%s>" % (balise, balise), re.S | re.I)
    m = motif.search(html)
    if not m:
        return html, False
    if m.group(0) == nouveau:
        return html, True
    return html[:m.start()] + nouveau + html[m.end():], True


def pages_publiques() -> list[Path]:
    return sorted(p for p in RACINE.glob("*.html")
                  if p.name not in EXCLUES and not p.name.startswith("google"))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    ecarts, sans_bloc, ecarts_ld = [], [], []
    for page in pages_publiques():
        brut = page.read_text(encoding="utf-8")
        attendu_h, attendu_f = header_pour(page.name), footer_pour(page.name)
        test = brut
        test, ok_h = remplacer(test, "header", attendu_h)
        test, ok_f = remplacer(test, "footer", attendu_f)
        if not (ok_h and ok_f):
            sans_bloc.append(page.name)
            continue
        if test != brut:
            ecarts.append(page.name)
        apres_ld, _ = harmoniser_html(test)
        if apres_ld != test:
            ecarts_ld.append(page.name)
            test = apres_ld
        if test != brut and args.apply:
            page.write_text(test, encoding="utf-8", newline="")

    # Page autonome /carte/ (hors pages_publiques, sans header/footer) : JSON-LD minimal.
    carte = RACINE / "carte" / "index.html"
    ecarts_carte = []
    if carte.exists():
        brut = carte.read_text(encoding="utf-8")
        apres, change = carte_avec_jsonld(brut)
        if change:
            ecarts_carte.append("carte/index.html")
            if args.apply:
                carte.write_text(apres, encoding="utf-8", newline="")

    total = len(pages_publiques())
    print(f"pages publiques: {total} | conformes: {total - len(ecarts) - len(sans_bloc)}"
          f" | a corriger: {len(ecarts)} | sans header/footer: {len(sans_bloc)}")
    print(f"jsonld #business: pages a corriger: {len(ecarts_ld)} | /carte/: "
          f"{'a corriger' if ecarts_carte else 'conforme'}")
    if ecarts:
        print("a corriger:", ", ".join(ecarts))
    if ecarts_ld:
        print("jsonld a corriger:", ", ".join(ecarts_ld))
    if ecarts_carte:
        print("jsonld /carte/ a corriger:", ", ".join(ecarts_carte))
    if sans_bloc:
        print("sans bloc:", ", ".join(sans_bloc))
    if args.check and (ecarts or ecarts_ld or ecarts_carte):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
