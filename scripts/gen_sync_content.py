"""Synchronise les doublons historiques (#faq, #mentions, #confidentialite).
Les pages .html sont les sources. --check est sans écriture (CI).
"""
import argparse
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def read(name):
    return (ROOT / name).read_text(encoding="utf-8")

def plain(value):
    return html.unescape(re.sub(r"<[^>]+>", "", value)).strip()

def build():
    index = read("index.html")
    pairs = re.findall(r'<details(?:\s[^>]*)?>\s*<summary><strong>(.*?)</strong></summary>\s*<p>(.*?)</p>\s*</details>', read("faq.html"), re.S)
    if not pairs:
        raise ValueError("FAQ canonique vide ou format non reconnu")
    details = "\n".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in pairs)
    index, n = re.subn(r'(<div class="wrap section faq">).*?(</div></section>)',
                       lambda m: m.group(1)+"\n"+details+"\n"+m.group(2), index, count=1, flags=re.S)
    assert n == 1
    m = re.search(r'<script type="application/ld\+json">\s*(.*?)\s*</script>', index, re.S)
    data = json.loads(m.group(1))
    found = False
    for node in data["@graph"]:
        if node.get("@type") == "FAQPage":
            found = True
            node["mainEntity"] = [{"@type":"Question","name":plain(q),"acceptedAnswer":{"@type":"Answer","text":plain(a)}} for q,a in pairs]
    assert found
    # Préserver le format actuel en cas d'identité sémantique.
    if data != json.loads(m.group(1)):
        index = index[:m.start(1)] + json.dumps(data, ensure_ascii=False, indent=2) + index[m.end(1):]
    for ident, filename, title in (
            ("mentions", "mentions-legales.html", "Mentions légales"),
            ("confidentialite", "politique-confidentialite.html", "Politique de confidentialité")):
        canonical = re.search(r"<h1>"+title+r"</h1>\n(.*?)\n\s*</div>\s*</section>", read(filename), re.S)
        assert canonical, filename
        source = canonical.group(1).strip()
        pattern = r'(<section class="page" id="'+ident+r'".*?<div class="wrap section legal">).*?(</div></section>)'
        index, n = re.subn(pattern, lambda m:m.group(1)+"\n"+source+"\n"+m.group(2), index, count=1, flags=re.S)
        assert n == 1, ident
    return index

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    output = build()
    if output != read("index.html"):
        if args.check:
            raise SystemExit("Doublons FAQ/mentions/confidentialité divergents : relancer gen_sync_content.py")
        (ROOT / "index.html").write_text(output, encoding="utf-8")
    print("FAQ, mentions légales et politique de confidentialité synchronisées.")
