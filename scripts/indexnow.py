"""Soumet les URLs du sitemap a IndexNow (Bing, Yandex, Seznam...).

La cle de verification est deja publiee a la racine du site :
https://ungelec.fr/<cle>.txt

Usage : python scripts/indexnow.py
"""
import json
import pathlib
import re
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
KEY = "fc50cc0811b042a7a3387309b06de3d2"


def main() -> int:
    urls = re.findall(r"<loc>([^<]+)</loc>", (ROOT / "sitemap.xml").read_text(encoding="utf-8"))
    payload = {
        "host": "ungelec.fr",
        "key": KEY,
        "keyLocation": f"https://ungelec.fr/{KEY}.txt",
        "urlList": urls,
    }
    body = json.dumps(payload).encode("utf-8")
    for endpoint in ("https://api.indexnow.org/indexnow", "https://www.bing.com/indexnow"):
        request = urllib.request.Request(
            endpoint, data=body, headers={"Content-Type": "application/json; charset=utf-8"}
        )
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                print(f"{endpoint} -> {response.status} {response.reason}")
        except Exception as exc:  # noqa: BLE001
            print(f"{endpoint} -> ERREUR {exc}")
            return 1
    print(f"urls soumises : {len(urls)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
