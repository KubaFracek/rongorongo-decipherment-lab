"""Fetch all root-level pre-1941 Rapa Nui chapters from rapanui.polycorpora.org/{slug}."""
from __future__ import annotations

import pathlib
import re
import warnings
import requests

warnings.filterwarnings("ignore")

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "external" / "rapanui" / "chapters"
OUT.mkdir(parents=True, exist_ok=True)
HEADERS = {"User-Agent": "RongorongoResearchLab/1.0 (academic non-commercial research)"}


def main():
    # Collect all real chapter slugs from the 5 downloaded book index HTMLs
    slugs = set()
    for fn in ["book_ariki.html", "book_englert1.html", "book_englert2.html", "book_ethnology.html", "book_solar.html"]:
        p = ROOT / "data" / "external" / "rapanui" / fn
        if not p.exists():
            continue
        html = p.read_text(encoding="utf-8", errors="ignore")
        for h in re.findall(r'href=["\']([^"\']+)["\']', html):
            if re.match(r"^(ariki|tradiciones|costumbres|ethnology|solar)\d+$", h):
                slugs.add(h)
    slugs = sorted(slugs)
    print(f"Found {len(slugs)} authentic pre-1941 Rapa Nui chapter slugs: {slugs[:10]} ... {slugs[-5:]}")
    ok = 0
    tot_bytes = 0
    for s in slugs:
        url = f"https://rapanui.polycorpora.org/{s}"
        try:
            r = requests.get(url, headers=HEADERS, timeout=20, verify=False)
            if r.status_code == 200 and "Error 404" not in r.text and len(r.text) > 1500:
                (OUT / f"{s}.html").write_text(r.text, encoding="utf-8")
                ok += 1
                tot_bytes += len(r.text)
        except Exception as e:
            print(f"  [ERR] {s}: {e}")
    print(f"Successfully downloaded {ok}/{len(slugs)} chapters ({tot_bytes:,d} chars total) -> {OUT}")
    # Inspect one downloaded chapter to verify pure Rapa Nui text column!
    sample = sorted(OUT.glob("*.html"))[0]
    txt = sample.read_text(encoding="utf-8", errors="ignore")
    body = txt[txt.find("<table") : txt.find("<table") + 1500]
    print(f"\nSample chapter ({sample.name}) table preview:\n{body}")


if __name__ == "__main__":
    main()
