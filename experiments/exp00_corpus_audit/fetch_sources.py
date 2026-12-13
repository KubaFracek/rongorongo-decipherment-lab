"""Stage A (exp00_corpus_audit): Fetch primary public Rongorongo corpus & Old Rapa Nui / Polynesian corpora
into D:\\Dev\\BYBLOS\\Rongorongo\\data\\external\\ with full SHA-256 provenance manifest!

Sources fetched:
  1. Complete 26-tablet Rongorongo JSON corpus (Barthel/CEIPP via rongorongo.top/api/v1/corpus + ligatures + glyphs)
  2. Direct kohaumotu.org CEIPP/Barthel tablet XML/HTML corpus cross-check (for connection markers . - : ; *)
  3. Authentic pre-1941 Rapa Nui Corpus (rapanui.polycorpora.org — Davletshin, Kozmin & Korovina, RAS)
  4. kohaumotu.org Rapa Nui Dictionary (if reachable)
  5. Open comparative Polynesian corpora (Hawaiian/Maori/Tahitian from Universal Dependencies / Gutenberg / GitHub)
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import re
import time
import urllib.parse
import requests

ROOT = pathlib.Path(__file__).resolve().parents[2]
EXT = ROOT / "data" / "external"
EXT.mkdir(parents=True, exist_ok=True)

HEADERS = {"User-Agent": "RongorongoResearchLab/1.0 (academic non-commercial computational epigraphy)"}


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def fetch_save(url: str, rel_path: str, timeout: int = 45) -> dict:
    out = EXT / rel_path
    out.parent.mkdir(parents=True, exist_ok=True)
    try:
        r = requests.get(url, headers=HEADERS, timeout=timeout)
        if r.status_code == 200 and len(r.content) > 50:
            out.write_bytes(r.content)
            print(f"  [OK] {rel_path:48s} ({len(r.content):9,d} bytes) <- {url}")
            return {"url": url, "path": rel_path, "status": 200, "bytes": len(r.content), "sha256": sha256_bytes(r.content)}
        else:
            print(f"  [WARN] HTTP {r.status_code} ({len(r.content)} B) <- {url}")
            return {"url": url, "path": rel_path, "status": r.status_code, "bytes": len(r.content)}
    except Exception as e:
        print(f"  [ERR] {type(e).__name__}: {e} <- {url}")
        return {"url": url, "path": rel_path, "error": str(e)}


def main():
    manifest = {"fetched_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "sources": []}

    print("=== 1. FETCHING RONGORONGO CORPUS (26 TABLETS, GLYPHS, LIGATURES) ===")
    manifest["sources"].append(fetch_save("https://rongorongo.top/api/v1/corpus", "rongorongo/rongorongo_top_corpus.json", timeout=60))
    manifest["sources"].append(fetch_save("https://rongorongo.top/api/v1/glyphs", "rongorongo/rongorongo_top_glyphs.json", timeout=45))
    manifest["sources"].append(fetch_save("https://rongorongo.top/api/v1/ligatures", "rongorongo/rongorongo_top_ligatures.json", timeout=45))
    manifest["sources"].append(fetch_save("https://rongorongo.top/api/v1/tablets", "rongorongo/rongorongo_top_tablets.json", timeout=45))

    # Also check kohaumotu.org XML / codes-only corpus for direct CEIPP cross-verification!
    manifest["sources"].append(fetch_save("http://kohaumotu.org/Rongorongo/xml/index.html", "rongorongo/kohaumotu_xml_index.html", timeout=30))
    manifest["sources"].append(fetch_save("http://kohaumotu.org/Rongorongo/xml/corpus.xml", "rongorongo/kohaumotu_corpus.xml", timeout=45))
    manifest["sources"].append(fetch_save("http://kohaumotu.org/Rongorongo/xml/A.xml", "rongorongo/kohaumotu_A.xml", timeout=30))

    print("\n=== 2. FETCHING AUTHENTIC PRE-1941 RAPA NUI CORPUS (rapanui.polycorpora.org) ===")
    idx_res = fetch_save("https://rapanui.polycorpora.org/text", "rapanui/polycorpora_index.html", timeout=30)
    manifest["sources"].append(idx_res)
    if idx_res.get("status") == 200:
        html = (EXT / "rapanui/polycorpora_index.html").read_text(encoding="utf-8", errors="ignore")
        # Extract linked text pages
        hrefs = sorted(set(re.findall(r'href=["\']([^"\']+)["\']', html)))
        text_links = [h for h in hrefs if any(k in h.lower() for k in ("text/", "englert", "metraux", "vives", "solar", "193", "194", "192"))]
        print(f"  Found {len(text_links)} candidate Rapa Nui text links on polycorpora: {text_links[:12]}")
        for i, h in enumerate(text_links[:15]):
            full_url = urllib.parse.urljoin("https://rapanui.polycorpora.org/text", h)
            slug = re.sub(r"[^a-zA-Z0-9._-]+", "_", h.strip("/")) or f"doc_{i}"
            if not slug.endswith(".html"):
                slug += ".html"
            manifest["sources"].append(fetch_save(full_url, f"rapanui/poly_{slug}", timeout=30))

    # Also check Rapa Nui dictionary on kohaumotu.org
    manifest["sources"].append(fetch_save("http://kohaumotu.org/Rongorongo/Dictionary/index.html", "rapanui/kohaumotu_dict_index.html", timeout=30))

    print("\n=== 3. FETCHING COMPARATIVE POLYNESIAN CORPORA (MAORI, HAWAIIAN, TAHITIAN) ===")
    # Wikipedia / UD / Gutenberg public Polynesian texts
    # 1. Universal Dependencies Maori & Hawaiian? Check raw GitHub UD / Project Gutenberg Hawaiian/Maori texts!
    # Project Gutenberg: Hawaiian Legends / Maori Legends / Tahitian texts
    manifest["sources"].append(fetch_save("https://www.gutenberg.org/cache/epub/48836/pg48836.txt", "polynesian/gutenberg_maori_check.txt", timeout=30))
    # Also fetch clean Wikipedia articles in Maori (mi), Tahitian (ty), Hawaiian (haw) via MediaWiki API (fast, public CC-BY-SA, 100% genuine Polynesian prose!)
    for lang, label in [("ty", "tahitian"), ("haw", "hawaiian"), ("mi", "maori")]:
        api_url = f"https://{lang}.wikipedia.org/w/api.php?action=query&generator=random&grnnamespace=0&grnlimit=40&prop=extracts&explaintext=1&format=json"
        # Grab 3 batches of 40 random articles (or top articles) -> clean multi-thousand-word Polynesian prose!
        # Better: use list=allpages or random with fixed seed? Even better: search/category or deterministic allpages from 'A'!
        det_url = f"https://{lang}.wikipedia.org/w/api.php?action=query&generator=allpages&gapnamespace=0&gapfrom=A&gaplimit=50&prop=extracts&explaintext=1&exlimit=20&format=json"
        manifest["sources"].append(fetch_save(det_url, f"polynesian/wiki_{label}_batch1.json", timeout=30))
        det_url2 = f"https://{lang}.wikipedia.org/w/api.php?action=query&generator=allpages&gapnamespace=0&gapfrom=K&gaplimit=50&prop=extracts&explaintext=1&exlimit=20&format=json"
        manifest["sources"].append(fetch_save(det_url2, f"polynesian/wiki_{label}_batch2.json", timeout=30))
        det_url3 = f"https://{lang}.wikipedia.org/w/api.php?action=query&generator=allpages&gapnamespace=0&gapfrom=T&gaplimit=50&prop=extracts&explaintext=1&exlimit=20&format=json"
        manifest["sources"].append(fetch_save(det_url3, f"polynesian/wiki_{label}_batch3.json", timeout=30))

    (EXT / "sources_manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nSaved manifest to {EXT / 'sources_manifest.json'}")


if __name__ == "__main__":
    main()
