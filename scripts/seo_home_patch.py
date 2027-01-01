#!/usr/bin/env python3
"""Passe SEO sur l'accueil : JSON-LD, outline H1, dimensions d'images.

Chaque étape est idempotente et vérifiée par assertion. Le fichier est écrit
en UTF-8 sans BOM, avec les fins de ligne CRLF d'origine.

Usage : python scripts/seo_home_patch.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "index.html"

JSONLD = """<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": ["Electrician", "HomeAndConstructionBusiness", "LocalBusiness"],
      "@id": "https://ungelec.fr/#business",
      "name": "UNGÉLEC",
      "alternateName": ["Bunly UNG E.I.", "Bunly UNG", "UNG Bunly"],
      "description": "Électricien et multi-services à Malafretaz (01340) : éclairage, prises et interrupteurs, recherche de panne, tableau électrique sur devis, borne de recharge jusqu'à 3,7 kW, domotique, caméras et interphonie, débouchage de fourreau télécom, petit bricolage et aide informatique.",
      "url": "https://ungelec.fr/",
      "telephone": "+33681924029",
      "email": "contact@ungelec.fr",
      "image": "https://ungelec.fr/og-cover.png",
      "address": {
        "@type": "PostalAddress",
        "streetAddress": "370 route du Costal",
        "addressLocality": "Malafretaz",
        "postalCode": "01340",
        "addressRegion": "Ain",
        "addressCountry": "FR"
      },
      "geo": { "@type": "GeoCoordinates", "latitude": 46.3247, "longitude": 5.1475 },
      "openingHoursSpecification": [
        { "@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Thursday", "Friday"], "opens": "08:00", "closes": "19:00" },
        { "@type": "OpeningHoursSpecification", "dayOfWeek": ["Wednesday", "Saturday"], "opens": "08:00", "closes": "12:00" }
      ],
      "priceRange": "€€",
      "areaServed": [
        {
          "@type": "GeoCircle",
          "name": "Déplacement offert jusqu'à 30 km par la route depuis Malafretaz",
          "geoMidpoint": { "@type": "GeoCoordinates", "latitude": 46.3247, "longitude": 5.1475 },
          "geoRadius": 30000
        },
        {
          "@type": "GeoCircle",
          "name": "Zone d'intervention jusqu'à 100 km, au-delà de 50 km sur devis",
          "geoMidpoint": { "@type": "GeoCoordinates", "latitude": 46.3247, "longitude": 5.1475 },
          "geoRadius": 100000
        },
        { "@type": "City", "name": "Malafretaz" },
        { "@type": "City", "name": "Montrevel-en-Bresse" },
        { "@type": "City", "name": "Jayat" },
        { "@type": "City", "name": "Marsonnas" },
        { "@type": "City", "name": "Attignat" },
        { "@type": "City", "name": "Polliat" },
        { "@type": "City", "name": "Viriat" },
        { "@type": "City", "name": "Bourg-en-Bresse" },
        { "@type": "City", "name": "Saint-Denis-lès-Bourg" },
        { "@type": "City", "name": "Ceyzériat" },
        { "@type": "City", "name": "Mâcon" }
      ],
      "hasOfferCatalog": {
        "@type": "OfferCatalog",
        "name": "Services à domicile",
        "itemListElement": [
          { "@type": "Offer", "itemOffered": { "@type": "Service", "name": "Éclairage intérieur, spots, plafonniers et appliques" } },
          { "@type": "Offer", "itemOffered": { "@type": "Service", "name": "Prises, interrupteurs et ajout de point" } },
          { "@type": "Offer", "itemOffered": { "@type": "Service", "name": "Recherche de panne et mise en sécurité" } },
          { "@type": "Offer", "itemOffered": { "@type": "Service", "name": "Tableau électrique et rénovation sur devis" } },
          { "@type": "Offer", "itemOffered": { "@type": "Service", "name": "Borne de recharge jusqu'à 3,7 kW" } },
          { "@type": "Offer", "itemOffered": { "@type": "Service", "name": "Domotique et maison connectée" } },
          { "@type": "Offer", "itemOffered": { "@type": "Service", "name": "Caméras, interphones et capteurs" } },
          { "@type": "Offer", "itemOffered": { "@type": "Service", "name": "Débouchage de fourreau télécom privatif" } },
          { "@type": "Offer", "itemOffered": { "@type": "Service", "name": "Petit bricolage et aide informatique" } }
        ]
      },
      "sameAs": ["https://g.page/r/CTxR1ZUKkInJEBQ"],
      "identifier": { "@type": "PropertyValue", "name": "SIREN", "value": "824533103" }
    },
    {
      "@type": "FAQPage",
      "@id": "https://ungelec.fr/#faq",
      "mainEntity": [
        {
          "@type": "Question",
          "name": "Puis-je demander une petite intervention seule ?",
          "acceptedAnswer": { "@type": "Answer", "text": "Oui. Indiquez la prestation et la commune. Le montant correspondant vous est précisé avant accord." }
        },
        {
          "@type": "Question",
          "name": "Puis-je regrouper plusieurs petits travaux ?",
          "acceptedAnswer": { "@type": "Answer", "text": "Oui. Listez-les lors de votre demande pour que je puisse prévoir le temps et le matériel." }
        },
        {
          "@type": "Question",
          "name": "Le déplacement est-il offert à Bourg-en-Bresse et à Mâcon ?",
          "acceptedAnswer": { "@type": "Answer", "text": "Bourg-en-Bresse se situe à environ 16 km : le déplacement y est offert. Pour Mâcon (environ 30 km jusqu'au centre), la gratuité dépend de l'adresse réelle, confirmée sur la carte. Partout, le déplacement est offert jusqu'à 30 km par l’itinéraire routier le plus court sans autoroute, en aller simple depuis le centre de Malafretaz, puis 25 € de plus de 30 à 40 km, 45 € de plus de 40 à 50 km, sur devis au-delà de 50 km." }
        },
        {
          "@type": "Question",
          "name": "Fournissez-vous le matériel ?",
          "acceptedAnswer": { "@type": "Answer", "text": "Les fournitures éventuelles sont chiffrées à part. Si vous avez déjà du matériel, indiquez les références pour vérifier sa compatibilité." }
        },
        {
          "@type": "Question",
          "name": "Quelles photos envoyer ?",
          "acceptedAnswer": { "@type": "Answer", "text": "Une vue d'ensemble et un détail de l'élément concerné suffisent souvent. Vous pouvez les joindre à votre message une fois votre messagerie ouverte." }
        },
        {
          "@type": "Question",
          "name": "Quand le rendez-vous est-il confirmé ?",
          "acceptedAnswer": { "@type": "Answer", "text": "Après examen de votre demande et accord sur l'intervention, je vous confirme le créneau." }
        }
      ]
    }
  ]
}
</script>
"""

DIMS = {
    "spots": ("1446", "1088"),
    "salon": ("1448", "1086"),
    "prises": ("1448", "1086"),
    "tv": ("1086", "1448"),
    "spots-plafond-palier": ("1448", "1086"),
    "spots-eclairage-escalier": ("1448", "1086"),
}

PRELOAD = '<link rel="preload" as="image" href="img/spots.jpg" fetchpriority="high">'


def main() -> None:
    original = INDEX.read_bytes()
    text = original.decode("utf-8")
    changes = []

    # 1. Déduplication du preload (une seule occurrence) et CRLF homogène.
    text, n = re.subn(re.escape(PRELOAD) + r"\r?\n" + re.escape(PRELOAD), PRELOAD, text)
    changes.append(f"preload duplique retire: {n}")
    text = text.replace('href="https://ungelec.fr/">\n' + PRELOAD, 'href="https://ungelec.fr/">\r\n' + PRELOAD)

    # 2. JSON-LD sur l'accueil (perdu lors de la republication v50).
    if '"@id": "https://ungelec.fr/#business"' not in text:
        anchor = PRELOAD + "\r\n<style>"
        assert text.count(anchor) == 1, "ancre preload ambigue"
        text = text.replace(
            anchor, PRELOAD + "\r\n" + JSONLD.rstrip("\n") + "\r\n<style>", 1
        )
        changes.append("JSON-LD Electrician + FAQPage ajoute")

    # 3. Un seul H1 : le titre du hero. Les titres de sections passent en H2.
    if text.count('<h1 id="titre-services"') == 1:
        text, n = re.subn(
            r'<h1 id="titre-(?!accueil")([a-z-]+)">(.*?)</h1>',
            r'<h2 id="titre-\1">\2</h2>',
            text,
            flags=re.S,
        )
        assert n == 7, f"h1 convertis: {n}"
        changes.append(f"h1 -> h2: {n}")

    # 4. Dimensions explicites + chargement paresseux des photos secondaires.
    def with_dims(m: re.Match) -> str:
        tag, key = m.group(0), m.group(1)
        if "width=" in tag or 'fetchpriority="high"' in tag:
            return tag
        width, height = DIMS[key]
        extra = f' width="{width}" height="{height}" loading="lazy" decoding="async"'
        return tag[:-1].rstrip() + extra + ">"

    text, n = re.subn(
        r'<img\b(?=[^>]*\bdata-photo="([a-z-]+)")[^>]*>', with_dims, text
    )
    assert n == 12, f"images traitees: {n}"
    changes.append(f"images avec dimensions: {n}")

    # 5. CSS : les titres de sections gardent le rendu exact de l'ancien H1.
    if ".intro h1{" in text:
        text, n = re.subn(r"\.intro h1\{", ".intro h1,.intro h2{", text)
        assert n == 1
        changes.append("CSS .intro h2 aligne sur .intro h1")

    INDEX.write_bytes(text.encode("utf-8"))

    data = INDEX.read_text(encoding="utf-8")
    blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', data, re.S)
    for block in blocks:
        json.loads(block)
    print(json.dumps({
        "changes": changes,
        "bytes_before": len(original),
        "bytes_after": len(text.encode("utf-8")),
        "jsonld_blocks": len(blocks),
        "h1": len(re.findall(r"<h1\b", data)),
        "h2": len(re.findall(r"<h2\b", data)),
        "imgs_sans_dimensions": len([
            m for m in re.finditer(r"<img\b[^>]*>", data) if "width=" not in m.group(0)
        ]),
    }, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
