"""Consistency audit for the public price schedule. No new prices are inferred."""
from pathlib import Path
import json
import re
import html

root = Path(__file__).resolve().parents[1]
def read(name):
    return (root / name).read_text(encoding="utf-8")
def plain(s):
    return " ".join(html.unescape(re.sub(r"<[^>]*>", " ", s)).split())

tarifs, js, home, llms = [read(p) for p in ("tarifs.html", "script.js", "index.html", "llms.txt")]
catalog = json.loads(re.search(r"var catalog=(\{[^\n]+\});", js).group(1))
options = re.findall(r'<option value="([^"]+)">([^<]+)</option>', tarifs)
priced = {k: v["price"] for k, v in catalog.items() if v["price"] is not None}
for key, item in catalog.items():
    labels = [plain(label) for value, label in options if value == key]
    assert len(labels) == 3, (key, labels)
    for label in labels:
        if item["price"] is None:
            assert "sur devis" in label, (key, label)
        else:
            assert re.search(r"\b" + str(item["price"]) + r"\s*€", label), (key, label)

# Map all published line items to their matching AI summary; fixed reference
# prices reflect the current approved schedule, not an automatic market estimate.
rows = [(plain(label), plain(value)) for label, value in re.findall(
    r"<li><span>(.*?)</span><b>(.*?)</b></li>", tarifs)]
expected = [
    ("Fixation TV (support fourni par vous)",130), ("TV + rangement des câbles / goulotte",170),
    ("Montage meuble simple",100), ("Armoire / lit / buffet",190),
    ("Placard ou porte coulissante",300), ("Étagère / tringle / miroir / cadre",85),
    ("Entretien, dépannage sanitaire & robinetterie (flexible, siphon, joint)",105),
    ("Pose mitigeur simple",130), ("Pose cuvette WC",170), ("Caméra IP (pose + config.)",175),
    ("Demi-journée sur place (4 h)",200), ("Journée sur place (8 h)",400),
    ("Taux horaire multi-services",50), ("Remplacement prise ou interrupteur",110),
    ("Nouvelle prise en saillie",150), ("Pose va-et-vient",160),
    ("Plafonnier / applique (point existant)",115), ("Dépannage / diagnostic",135),
    ("Mise en sécurité tableau (léger)",500), ("Taux horaire électricité",70)]
row_map = dict(rows)
for label, amount in expected:
    assert label in row_map and re.search(r"\b"+str(amount)+r"\s*€",row_map[label]), (label, amount)
    ai_label = label.replace(" (flexible, siphon, joint)", "")
    if label == "TV + rangement des câbles / goulotte":
        ai_label = "avec rangement des câbles / goulotte"
    assert re.search(re.escape(ai_label)+r"[^\n]*?\b"+str(amount)+r"\s*€", llms, re.I), (label, amount, "llms.txt")
assert priced == {"tv":130,"tv-cables":170,"meuble":100,"etagere":85,"prise":110,
                  "luminaire":115,"diagnostic":135,"prise-neuve":150,"va-et-vient":160,"tableau-securite":500}
assert 4 * 50 == 200 and 8 * 50 == 400
assert "Pas de minimum général" in tarifs
assert "Aucun minimum général" in llms
assert "70 €" in home and "50 €" in home
travel = "offert jusqu'à 10 km, puis 30 € (plus de 10 à 20 km), 45 € (plus de 20 à 30 km), 60 € (plus de 30 à 50 km)"
pages = sorted(root.glob("electricien-*.html"))
assert len(pages)==14
for p in pages:
    assert travel in plain(p.read_text(encoding="utf-8")), p.name
for raw in (home, tarifs, llms):
    assert travel in plain(raw)
for label, value in [("Plus de 10 à 20 km","30"),("Plus de 20 à 30 km","45"),("Plus de 30 à 50 km","60")]:
    assert f'<option value="{value}">{label}</option>' in tarifs
article=read("conseil-prix-tableau-electrique.html")
assert "500 €" in article and "1 400 €" not in article and "190 €" not in article
assert "sur devis" in article
for raw in (home, tarifs, llms):
    assert "30 %" in raw and "30 jours" in raw
print(f"OK: {len(expected)} tariff items, {len(catalog)} estimator choices × 3, {len(pages)} local pages; travel, terms and AI summary.")
