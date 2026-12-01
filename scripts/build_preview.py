"""Build only public-facing assets for the isolated, non-indexable V3 preview."""
from pathlib import Path
import shutil
import re
root = Path(__file__).resolve().parents[1]
out = root / "preview-dist"
if out.exists():
    shutil.rmtree(out)
out.mkdir()
for p in root.iterdir():
    if not p.is_file():
        continue
    if p.suffix.lower() == ".html" and not p.name.startswith("google"):
        s = p.read_text(encoding="utf-8")
        s = re.sub(r'<meta\s+name=["\']robots["\'][^>]*>', '', s, flags=re.I)
        s = re.sub(r'<meta\s+name=["\']google-site-verification["\'][^>]*>', '', s, flags=re.I)
        s = re.sub(r'<head\b[^>]*>', lambda m: m.group(0) + '\n<meta name="robots" content="noindex, nofollow, noarchive">', s, count=1, flags=re.I)
        (out / p.name).write_text(s, encoding="utf-8")
    elif p.name in {"styles.css", "script.js", "outils.js", "ev-index.js", "manifest.webmanifest"} or p.suffix.lower() in {".svg", ".png", ".jpg", ".jpeg", ".webp", ".ico"}:
        shutil.copyfile(p, out / p.name)
(out / "config.js").write_text('window.UNG_CONFIG = {};\n', encoding="utf-8")
(out / "robots.txt").write_text('User-agent: *\nAllow: /\n', encoding="utf-8")
assert (out / "index.html").is_file()
assert (out / "tarifs.html").is_file()
assert (out / "outils.html").is_file()
assert (out / "outils.js").is_file()
assert (out / "ev-index.js").is_file()
assert not (out / "sitemap.xml").exists()
assert all('noindex' in p.read_text(encoding="utf-8") for p in out.glob("*.html"))
print("Preview built:", len(list(out.glob("*.html"))), "HTML pages; no live form configuration.")
