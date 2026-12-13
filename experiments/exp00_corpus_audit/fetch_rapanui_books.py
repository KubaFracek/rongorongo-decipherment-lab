"""Fetch all 5 authentic pre-1941 Rapa Nui books from rapanui.polycorpora.org
(ariki, englert1, englert2, ethnology, solar), CEIPP Parallel Texts & Barthel index,
and clean Hawaiian/Maori/Tahitian comparative texts.
"""
from __future__ import annotations

import pathlib
import re
import urllib.parse
import warnings
import requests

warnings.filterwarnings("ignore")

ROOT = pathlib.Path(__file__).resolve().parents[2]
EXT = ROOT / "data" / "external"
HEADERS = {"User-Agent": "RongorongoResearchLab/1.0 (academic non-commercial research)"}


def fetch_poly_books():
    print("=== 1. FETCHING ALL 5 PRE-1941 RAPA NUI BOOKS (rapanui.polycorpora.org) ===")
    out = EXT / "rapanui"
    for slug in ["ariki", "englert1", "englert2", "ethnology", "solar"]:
        url = f"https://rapanui.polycorpora.org/{slug}"
        try:
            r = requests.get(url, headers=HEADERS, timeout=45, verify=False)
            (out / f"book_{slug}.html").write_text(r.text, encoding="utf-8")
            print(f"  [OK] book_{slug}.html ({len(r.text):9,d} chars, HTTP {r.status_code})")
            # Check if it's an index of chapters/subpages
            hrefs = sorted(set(re.findall(r'href=["\']([^"\']+)["\']', r.text)))
            subs = [h for h in hrefs if not h.startswith("http") and h not in ("text", "search1", "favicon.ico", "/", slug, "ariki", "englert1", "englert2", "ethnology", "solar") and not h.startswith("#") and not h.endswith(".css")]
            if subs:
                print(f"       sub-links ({len(subs)}): {subs[:10]}")
                for sh in subs[:25]:
                    surl = urllib.parse.urljoin(url + "/", sh)
                    sr = requests.get(surl, headers=HEADERS, timeout=30, verify=False)
                    sslug = re.sub(r"[^a-zA-Z0-9._-]+", "_", sh.strip("/"))
                    (out / f"book_{slug}_{sslug}.html").write_text(sr.text, encoding="utf-8")
        except Exception as e:
            print(f"  [ERR] {slug}: {e}")


def fetch_kohaumotu_extra():
    print("\n=== 2. FETCHING KOHAUMOTU PARALLEL TEXTS & BARTHEL CATALOG ===")
    out = EXT / "rongorongo"
    for name, url in [
        ("paralleltexts_index.html", "http://kohaumotu.org/Rongorongo/Paralleltexts/index.html"),
        ("barthel_index.html", "http://kohaumotu.org/Rongorongo/Barthel/index.html"),
        ("language.html", "http://kohaumotu.org/Rongorongo/language.html"),
    ]:
        try:
            r = requests.get(url, headers=HEADERS, timeout=30)
            (out / name).write_bytes(r.content)
            print(f"  [OK] {name:30s} ({len(r.content):8,d} bytes)")
        except Exception as e:
            print(f"  [ERR] {name}: {e}")


def check_polynesian_gutenberg():
    print("\n=== 3. CHECKING POLYNESIAN COMPARATIVE TEXTS ===")
    pdir = EXT / "polynesian"
    gm = pdir / "gutenberg_maori_check.txt"
    if gm.exists():
        txt = gm.read_text(encoding="utf-8", errors="ignore")
        print("  gutenberg_maori_check.txt preview:", repr(txt[:300]))
    # Fetch Project Gutenberg authentic Maori text (Nga Mahi a nga Tupuna - Sir George Grey, PG #13250 or similar) + Hawaiian (Fornander/Bible) + Tahitian!
    # Also fetch clean GitHub raw Polynesian texts (e.g., eBible/UDHR/etc.)
    urls = [
        ("maori_udhr.txt", "https://raw.githubusercontent.com/unicode-org/udhr/main/data/udhr/udhr_mri.xml"),
        ("tahitian_udhr.txt", "https://raw.githubusercontent.com/unicode-org/udhr/main/data/udhr/udhr_tah.xml"),
        ("hawaiian_udhr.txt", "https://raw.githubusercontent.com/unicode-org/udhr/main/data/udhr/udhr_haw.xml"),
        ("rapanui_udhr.txt", "https://raw.githubusercontent.com/unicode-org/udhr/main/data/udhr/udhr_rap.xml"),
        ("samoan_udhr.txt", "https://raw.githubusercontent.com/unicode-org/udhr/main/data/udhr/udhr_smo.xml"),
        # Authentic Maori book in Te Reo Maori on Gutenberg (PG #23584 / #43934)
        ("gutenberg_maori_legends.txt", "https://www.gutenberg.org/cache/epub/23584/pg23584.txt"),
    ]
    for fn, u in urls:
        try:
            r = requests.get(u, headers=HEADERS, timeout=25)
            if r.status_code == 200 and len(r.content) > 500:
                (pdir / fn).write_bytes(r.content)
                print(f"  [OK] {fn:32s} ({len(r.content):8,d} bytes)")
            else:
                print(f"  [SKIP] {fn} HTTP {r.status_code}")
        except Exception as e:
            print(f"  [ERR] {fn}: {e}")


if __name__ == "__main__":
    fetch_poly_books()
    fetch_kohaumotu_extra()
    check_polynesian_gutenberg()
