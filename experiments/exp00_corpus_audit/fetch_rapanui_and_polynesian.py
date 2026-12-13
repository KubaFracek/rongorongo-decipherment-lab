"""Fetch authentic pre-1941 Rapa Nui texts (rapanui.polycorpora.org), kohaumotu Rapa Nui Dictionary,
and clean multi-thousand-word Tahitian / Hawaiian / Maori comparative corpora + inspect Rongorongo corpus schemas.
"""
from __future__ import annotations

import json
import pathlib
import re
import urllib.parse
import warnings
import requests
import xml.etree.ElementTree as ET

warnings.filterwarnings("ignore")

ROOT = pathlib.Path(__file__).resolve().parents[2]
EXT = ROOT / "data" / "external"
HEADERS = {"User-Agent": "RongorongoResearchLab/1.0 (academic non-commercial research)"}


def fetch_polycorpora():
    print("=== 1. FETCHING RAPA NUI PARALLEL CORPUS (rapanui.polycorpora.org) ===")
    out_dir = EXT / "rapanui"
    out_dir.mkdir(parents=True, exist_ok=True)
    r = requests.get("https://rapanui.polycorpora.org/text", headers=HEADERS, timeout=30, verify=False)
    print(f"  Index HTTP {r.status_code}, {len(r.text)} chars")
    (out_dir / "polycorpora_index.html").write_text(r.text, encoding="utf-8")
    hrefs = sorted(set(re.findall(r'href=["\']([^"\']+)["\']', r.text)))
    print("  All hrefs:", hrefs[:25])
    # Follow all text document links
    doc_links = [h for h in hrefs if h.startswith("/text/") or h.startswith("text/") or (h.endswith(".html") and "index" not in h)]
    if not doc_links:
        doc_links = [h for h in hrefs if any(x in h.lower() for x in ("vives", "metraux", "englert", "text", "doc", "19"))]
    print(f"  Fetching {len(doc_links)} Rapa Nui documents...")
    for h in doc_links:
        url = urllib.parse.urljoin("https://rapanui.polycorpora.org/text/", h)
        try:
            rr = requests.get(url, headers=HEADERS, timeout=30, verify=False)
            slug = re.sub(r"[^a-zA-Z0-9._-]+", "_", h.strip("/"))
            if not slug.endswith(".html"):
                slug += ".html"
            (out_dir / f"poly_{slug}").write_text(rr.text, encoding="utf-8")
            print(f"    [OK] {slug:40s} ({len(rr.text):8,d} chars)")
            # Also check if sub-index contains chapter links!
            sub_hrefs = sorted(set(re.findall(r'href=["\']([^"\']+)["\']', rr.text)))
            sub_docs = [sh for sh in sub_hrefs if sh.startswith("/text/") and sh != h and len(sh) > len(h)]
            for sh in sub_docs[:30]:
                surl = urllib.parse.urljoin("https://rapanui.polycorpora.org", sh)
                sr = requests.get(surl, headers=HEADERS, timeout=30, verify=False)
                sslug = re.sub(r"[^a-zA-Z0-9._-]+", "_", sh.strip("/")) + ".html"
                (out_dir / f"poly_{sslug}").write_text(sr.text, encoding="utf-8")
                print(f"      [SUB] {sslug:38s} ({len(sr.text):7,d} chars)")
        except Exception as e:
            print(f"    [ERR] {h}: {e}")


def fetch_kohaumotu_dict():
    print("\n=== 2. INSPECTING & FETCHING KOHAUMOTU RAPA NUI DICTIONARY ===")
    idx = (EXT / "rapanui" / "kohaumotu_dict_index.html").read_text(encoding="utf-8", errors="ignore")
    hrefs = sorted(set(re.findall(r'href=["\']([^"\']+)["\']', idx)))
    print("  Dict hrefs:", hrefs[:20])
    for h in hrefs:
        if any(h.lower().endswith(ext) for ext in (".xml", ".html", ".txt", ".js")) and not h.startswith("http") and ".." not in h:
            url = urllib.parse.urljoin("http://kohaumotu.org/Rongorongo/Dictionary/", h)
            try:
                rr = requests.get(url, headers=HEADERS, timeout=25)
                if rr.status_code == 200 and len(rr.content) > 200:
                    slug = re.sub(r"[^a-zA-Z0-9._-]+", "_", h)
                    (EXT / "rapanui" / f"dict_{slug}").write_bytes(rr.content)
                    print(f"    [OK] dict_{slug:34s} ({len(rr.content):8,d} bytes)")
            except Exception as e:
                print(f"    [ERR] {h}: {e}")


def fetch_polynesian_wiki():
    print("\n=== 3. FETCHING CLEAN SUBSTANTIVE POLYNESIAN PROSE (MAORI, HAWAIIAN, TAHITIAN) ===")
    pdir = EXT / "polynesian"
    pdir.mkdir(parents=True, exist_ok=True)
    # Use search for core Polynesian/traditional words so we get long genuine prose articles (not 1-line stubs!)
    queries = {
        "mi": ["te", "tangata", "moana", "atua", "ariki", "waka", "whenua", "tamariki"],
        "haw": ["ka", "kanaka", "moana", "akua", "alii", "waa", "aina", "hawaii"],
        "ty": ["te", "taata", "moana", "atua", "arii", "fenua", "tahiti", "marama"],
    }
    for lang, qs in queries.items():
        all_texts = []
        seen_ids = set()
        for q in qs:
            url = f"https://{lang}.wikipedia.org/w/api.php"
            params = {
                "action": "query", "generator": "search", "gsrsearch": q, "gsrlimit": 20,
                "prop": "extracts", "explaintext": 1, "exlimit": 20, "format": "json",
            }
            try:
                r = requests.get(url, params=params, headers=HEADERS, timeout=25)
                pages = r.json().get("query", {}).get("pages", {})
                for pid, p in pages.items():
                    if pid in seen_ids:
                        continue
                    seen_ids.add(pid)
                    txt = p.get("extract", "")
                    if len(txt) >= 400:
                        all_texts.append({"id": pid, "title": p.get("title", ""), "text": txt})
            except Exception as e:
                print(f"  [ERR] {lang}/{q}: {e}")
        tot_words = sum(len(x["text"].split()) for x in all_texts)
        out = pdir / f"wiki_{lang}_clean.json"
        out.write_text(json.dumps(all_texts, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"  [OK] {lang}: {len(all_texts):3d} substantive articles, {tot_words:7,d} words -> {out.name}")


def inspect_rongorongo_schemas():
    print("\n=== 4. INSPECTING RONGORONGO CORPUS SCHEMAS (JSON & CEIPP XML) ===")
    j = json.loads((EXT / "rongorongo" / "rongorongo_top_corpus.json").read_text(encoding="utf-8"))
    print("  rongorongo_top_corpus.json top keys:", list(j.keys()) if isinstance(j, dict) else f"list[{len(j)}]")
    if isinstance(j, dict):
        for k, v in j.items():
            if isinstance(v, list):
                print(f"    {k}: list[{len(v)}], sample={str(v[0])[:180] if v else 'empty'}")
            elif isinstance(v, dict):
                print(f"    {k}: dict[{len(v)}], keys={list(v.keys())[:8]}")
            else:
                print(f"    {k}: {str(v)[:120]}")
    # Inspect kohaumotu_corpus.xml
    tree = ET.parse(EXT / "rongorongo" / "kohaumotu_corpus.xml")
    root = tree.getroot()
    print(f"  kohaumotu_corpus.xml root=<{root.tag}> children={len(root)}")
    child_tags = {}
    for ch in root:
        child_tags[ch.tag] = child_tags.get(ch.tag, 0) + 1
    print("    child tag counts:", child_tags)
    if len(root) > 0:
        first = root[0]
        print("    first child:", first.tag, first.attrib, "subchildren:", len(first))
        if len(first) > 0:
            sub = first[0]
            print("      sub[0]:", sub.tag, sub.attrib, "text:", repr((sub.text or "")[:100]), "subsub:", len(sub))
            if len(sub) > 0:
                print("        sub[0][0]:", sub[0].tag, sub[0].attrib, "text:", repr((sub[0].text or "")[:120]))


if __name__ == "__main__":
    fetch_polycorpora()
    fetch_kohaumotu_dict()
    fetch_polynesian_wiki()
    inspect_rongorongo_schemas()
