import pathlib, datetime
root = pathlib.Path(__file__).resolve().parent.parent
today = datetime.date.today().isoformat()
skip = {"404.html", "merci.html", "nfc.html"}
pages = []
for p in sorted(root.glob("*.html")):
    if p.name in skip or p.stem.endswith("-preview") or (p.name.startswith("google") and p.name.endswith(".html")):
        continue
    # Une page noindex (stub de redirection, page technique) n'a rien a faire
    # dans le sitemap : sinon le job refresh la reinjecte a chaque passage.
    head = p.read_text(encoding="utf-8", errors="ignore")[:2000].lower()
    if "noindex" in head:
        continue
    pages.append(p.name)

# Pages d'index de sous-dossier servies en /dossier/ (ex. /carte/) : elles
# doivent figurer dans le sitemap sous leur URL canonique sans index.html.
for d in sorted(root.glob("*/index.html")):
    raw = d.read_text(encoding="utf-8", errors="ignore")[:2000].lower()
    if "noindex" in raw or d.parent.name in ("node_modules", "scripts", "ops", "test-results"):
        continue
    pages.append(d.parent.name + "/")

def prio(name):
    if name in ("index.html", "index.html/"):
        return "1.0"
    if name.endswith("/index.html") or name == "carte/":
        return "0.8"
    if name in ("tarifs.html", "conseils.html"):
        return "0.9"
    if name.startswith("electricien-"):
        return "0.8"
    if name.startswith("conseil-"):
        return "0.7"
    return "0.5"

lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for name in pages:
    loc = "https://ungelec.fr/" + ("" if name == "index.html" else name)
    lines.append(f"  <url><loc>{loc}</loc><lastmod>{today}</lastmod><changefreq>monthly</changefreq><priority>{prio(name)}</priority></url>")
lines.append("</urlset>")
(root / "sitemap.xml").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("sitemap: %d urls" % len(pages))