"""Authentic Old Rapa Nui & Polynesian corpora, exact (C)V syllabifier, and calibrated
synthetic/real script controls for Rongorongo decipherment experiments.

Sources (all stored in D:\\Dev\\BYBLOS\\Rongorongo\\data\\external\\):
  - 95 pre-1941 Rapa Nui chapters from the Parallel Rapa Nui Corpus
    (rapanui.polycorpora.org: Englert 1939, Métraux 1937/1940, Vives Solar 1923).
  - Complete CEIPP / Englert-Fuentes Rapa Nui Dictionary (dict_dictionary_complete.html).
  - Polynesian UDHR & Wikipedia texts (Māori, Tahitian, Hawaiian, Samoan).
  - Read-only non-Polynesian comparanda (Linear B, Middle Egyptian AES) if present.
"""
from __future__ import annotations

import html as html_mod
import json
import pathlib
import random
import re
import unicodedata
from collections import Counter
from typing import Dict, List, Optional, Tuple

PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[1]
EXT_RAPANUI = PROJECT_ROOT / "data" / "external" / "rapanui"
EXT_POLY = PROJECT_ROOT / "data" / "external" / "polynesian"
BYBLOS_COMPARANDA = PROJECT_ROOT.parent / "BYBLOS_Codex_Handoff" / "data" / "external" / "comparanda"

# Old Rapa Nui 5-vowel system & 10-consonant (+ zero-onset) inventory
RAPANUI_VOWELS = ("a", "e", "i", "o", "u")
RAPANUI_CONSONANTS_WITH_GLOTTAL = ("", "p", "t", "k", "q", "m", "n", "G", "v", "r", "h")
# Here 'G' = velar nasal /ŋ/ (written 'ng' or Englert 'g'), 'q' = glottal stop /ʔ/ (written ' or ꞌ or ’)
RAPANUI_CONSONANTS_NO_GLOTTAL = ("", "p", "t", "k", "m", "n", "G", "v", "r", "h")

# Canonical Old Rapa Nui functional particles (high-frequency syntactic anchors!)
RAPANUI_PARTICLES = {
    "te", "he", "ki", "i", "e", "o", "a", "ko", "ku", "ka", "mo", "ma", "me",
    "no", "na", "ra", "era", "nei", "mai", "atu", "ai", "ana", "nga", "ga",
    "pe", "pa", "ta", "to", "tae", "ina", "hai", "hoi",
}


def strip_html(text: str) -> str:
    text = re.sub(r"<[^>]+>", " ", text)
    text = html_mod.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def load_rapanui_chapters() -> List[Dict[str, str]]:
    """Parse all 95 pre-1941 Rapa Nui chapters from rapanui.polycorpora.org.

    Each HTML table row has:
      <td><b>line_no</b></td><td>PURE RAPA NUI</td><td>Eng/Spa</td><td>Rus</td>
    """
    ch_dir = EXT_RAPANUI / "chapters"
    records: List[Dict[str, str]] = []
    if not ch_dir.exists():
        return records
    for fp in sorted(ch_dir.glob("*.html")):
        raw = fp.read_text(encoding="utf-8", errors="ignore")
        slug = fp.stem
        book = re.sub(r"\d+$", "", slug)
        # Extract table rows
        tbl_idx = raw.find("<table")
        if tbl_idx == -1:
            continue
        tbl = raw[tbl_idx:]
        rows = re.findall(r"<tr[^>]*>(.*?)</tr>", tbl, flags=re.S | re.I)
        rn_lines: List[str] = []
        en_lines: List[str] = []
        for r in rows:
            tds = re.findall(r"<td[^>]*>(.*?)</td>", r, flags=re.S | re.I)
            if len(tds) >= 2:
                rn = strip_html(tds[1])
                en = strip_html(tds[2]) if len(tds) >= 3 else ""
                # Filter header rows or empty cells
                if rn and not re.match(r"^(Rapa\s*Nui|Text|Line|\d+)$", rn, re.I):
                    rn_lines.append(rn)
                    en_lines.append(en)
        if rn_lines:
            records.append(
                {
                    "slug": slug,
                    "book": book,
                    "rapanui_text": "\n".join(rn_lines),
                    "gloss_text": "\n".join(en_lines),
                    "n_lines": len(rn_lines),
                }
            )
    return records


def load_ceipp_dictionary() -> Tuple[Dict[str, str], List[str]]:
    """Parse CEIPP/Englert-Fuentes Rapa Nui Dictionary.

    Returns:
      - lexicon: dict mapping normalized Rapa Nui headword -> English gloss
      - examples: list of Old Rapa Nui example phrases/chants from <i> tags
    """
    fp = EXT_RAPANUI / "dict_dictionary_complete.html"
    lexicon: Dict[str, str] = {}
    examples: List[str] = []
    if not fp.exists():
        return lexicon, examples
    raw = fp.read_text(encoding="utf-8", errors="ignore")
    # Match <dt>...</dt> followed by <dd>...</dd>
    entries = re.findall(r"<dt[^>]*>(.*?)</dt>\s*<dd[^>]*>(.*?)</dd>", raw, flags=re.S | re.I)
    for dt_raw, dd_raw in entries:
        head_clean = strip_html(dt_raw)
        gloss_clean = strip_html(dd_raw)
        # Extract embedded Old Rapa Nui italic phrases (filter short/English metalanguage)
        for it in re.findall(r"<i[^>]*>(.*?)</i>", dd_raw, flags=re.S | re.I):
            ph = strip_html(it).strip(" ,.;:")
            if len(ph.split()) >= 2:
                examples.append(ph)
        for hw in re.split(r"[,;/]", head_clean):
            hw = hw.strip()
            if hw:
                lexicon[hw.lower()] = gloss_clean
    return lexicon, examples


def normalize_rapanui_phonemic(text: str, keep_glottal: bool = False) -> str:
    """Normalize Old Rapa Nui orthography to strict phonemic ASCII representation.

    Handles both Englert orthography (`g` = /ŋ/, acute/circumflex accents on long vowels)
    and Métraux/modern orthography (`ng` = /ŋ/, macrons `ā ē ī ō ū`, glottal `'`, `’`, `ʻ`).
    Output alphabet:
      - vowels: a, e, i, o, u (long vowels optionally expanded to double vowel or single)
      - consonants: p, t, k, m, n, G (/ŋ/), v, r, h, and optionally q (/ʔ/)
      - whitespace preserved for word boundaries.
    """
    s = text.lower()
    # Replace curly apostrophes / okina with ASCII apostrophe
    s = s.replace("’", "'").replace("‘", "'").replace("ʻ", "'").replace("ꞌ", "'").replace("`", "'")
    # Handle macrons / circumflexes / acutes -> base vowel (strip diacritics via NFD)
    s = unicodedata.normalize("NFD", s)
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    # Unify velar nasal: 'ng' -> 'G', standalone 'g' (Englert orthography!) -> 'G'
    s = s.replace("ng", "G").replace("g", "G")
    # Hyphens in Rapa Nui compounds/reduplications separate words or morae -> space
    s = s.replace("-", " ").replace("–", " ").replace("—", " ")
    # Rare loanword consonants (f->h, s->t, l->r, w->v, b->p, d->t, c->k) — flag or map
    # Actually better: keep only words whose letters are strictly native Polynesian
    # to avoid Spanish/Tahitian loan contamination!
    if keep_glottal:
        s = s.replace("'", "q")
        allowed = set("aeioupktmnGvrhq ")
    else:
        s = s.replace("'", "")
        allowed = set("aeioupktmnGvrh ")
    # Replace punctuation with space
    s = re.sub(r"[^a-zA-Z0-9qG\s]", " ", s)
    words = []
    for w in s.split():
        # Drop numbers or words containing non-Rapa-Nui consonants (Spanish/English loans!)
        if all(ch in allowed for ch in w) and any(ch in "aeiou" for ch in w):
            # Must not end in a consonant (strict open syllable Polynesian phonotactics!)
            if w[-1] in "aeiou":
                words.append(w)
    return " ".join(words)


def word_to_cv_syllables(word: str, keep_glottal: bool = False) -> Optional[List[str]]:
    """Decompose a single normalized Old Rapa Nui word into strict (C)V open syllables.

    Example:
      'tangata' (normalized 'taGata') -> ['ta', 'Ga', 'ta']
      'ariki'                         -> ['a', 'ri', 'ki']
      'rongorongo' ('roGoroGo')       -> ['ro', 'Go', 'ro', 'Go']
      'atua'                          -> ['a', 'tu', 'a']
      'moai'                          -> ['mo', 'a', 'i']
    Returns None if word violates strict (C)V phonotactics (e.g. loanword consonant cluster).
    """
    consonants = set("ptkmngGvrh" + ("q" if keep_glottal else ""))
    vowels = set("aeiou")
    syls: List[str] = []
    i = 0
    n = len(word)
    while i < n:
        ch = word[i]
        if ch in vowels:
            syls.append(ch)
            i += 1
        elif ch in consonants:
            if i + 1 < n and word[i + 1] in vowels:
                syls.append(ch + word[i + 1])
                i += 2
            else:
                # Consonant cluster or coda -> non-native loanword
                return None
        else:
            return None
    return syls if syls else None


def text_to_cv_stream(text: str, keep_glottal: bool = False) -> Tuple[List[str], List[List[str]]]:
    """Convert raw Rapa Nui / Polynesian text into:
      - flat stream of (C)V syllables (morae)
      - list of syllabified words (each word is a list of CV syllables)
    """
    norm = normalize_rapanui_phonemic(text, keep_glottal=keep_glottal)
    flat: List[str] = []
    words_syl: List[List[str]] = []
    for w in norm.split():
        s = word_to_cv_syllables(w, keep_glottal=keep_glottal)
        if s:
            words_syl.append(s)
            flat.extend(s)
    return flat, words_syl


def load_full_rapanui_corpus(keep_glottal: bool = False) -> Dict[str, object]:
    """Load the full authentic Old Rapa Nui corpus (95 pre-1941 chapters + dictionary chants)."""
    chapters = load_rapanui_chapters()
    lexicon, dict_examples = load_ceipp_dictionary()
    all_lines: List[str] = []
    by_book: Dict[str, List[str]] = {}
    for ch in chapters:
        lines = [ln.strip() for ln in ch["rapanui_text"].splitlines() if ln.strip()]
        all_lines.extend(lines)
        by_book.setdefault(ch["book"], []).extend(lines)
    raw_prose = "\n".join(all_lines)
    flat_syl, words_syl = text_to_cv_stream(raw_prose, keep_glottal=keep_glottal)
    norm_words = ["".join(w) for w in words_syl]
    return {
        "chapters": chapters,
        "by_book": by_book,
        "n_chapters": len(chapters),
        "n_lines": len(all_lines),
        "n_words": len(norm_words),
        "n_syllables": len(flat_syl),
        "unique_syllables": sorted(set(flat_syl)),
        "syllable_stream": flat_syl,
        "words_syl": words_syl,
        "words": norm_words,
        "lexicon": lexicon,
        "dict_examples": dict_examples,
    }


def load_polynesian_comparanda() -> Dict[str, List[str]]:
    """Load sister Polynesian CV syllable streams (Māori, Tahitian, Hawaiian, Samoan)."""
    out: Dict[str, List[str]] = {}
    # UDHR texts (strictly Polynesian)
    for lang, fn in [
        ("maori_udhr", "maori_udhr.txt"),
        ("tahitian_udhr", "tahitian_udhr.txt"),
        ("hawaiian_udhr", "hawaiian_udhr.txt"),
        ("samoan_udhr", "samoan_udhr.txt"),
    ]:
        p = EXT_POLY / fn
        if p.exists():
            txt = p.read_text(encoding="utf-8", errors="ignore")
            # Normalize sister-language consonants for strict CV syllabification:
            # Māori: wh->f, ng->G; Tahitian/Hawaiian/Samoan: l->r, f->f, s->s, w->v
            s = unicodedata.normalize("NFD", txt.lower())
            s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
            s = s.replace("wh", "f").replace("ng", "G").replace("'", "").replace("’", "").replace("ʻ", "")
            s = re.sub(r"[^a-zG\s]", " ", s)
            syls: List[str] = []
            cons = set("ptkmnGvrhflws")
            vows = set("aeiou")
            for w in s.split():
                if not w or w[-1] not in vows:
                    continue
                ws: List[str] = []
                i = 0
                ok = True
                while i < len(w):
                    if w[i] in vows:
                        ws.append(w[i])
                        i += 1
                    elif w[i] in cons and i + 1 < len(w) and w[i + 1] in vows:
                        ws.append(w[i : i + 2])
                        i += 2
                    else:
                        ok = False
                        break
                if ok and ws:
                    syls.extend(ws)
            out[lang] = syls

    # Hawaiian Wikipedia articles
    hw_p = EXT_POLY / "wiki_haw_clean.json"
    if hw_p.exists():
        docs = json.loads(hw_p.read_text(encoding="utf-8"))
        txt = " ".join(docs.values()) if isinstance(docs, dict) else " ".join(str(x) for x in docs)
        s = unicodedata.normalize("NFD", txt.lower())
        s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
        s = s.replace("'", "").replace("’", "").replace("ʻ", "")
        s = re.sub(r"[^a-z\s]", " ", s)
        syls = []
        cons = set("pkmnhlw")
        vows = set("aeiou")
        for w in s.split():
            if not w or w[-1] not in vows:
                continue
            ws = []
            i = 0
            ok = True
            while i < len(w):
                if w[i] in vows:
                    ws.append(w[i])
                    i += 1
                elif w[i] in cons and i + 1 < len(w) and w[i + 1] in vows:
                    ws.append(w[i : i + 2])
                    i += 2
                else:
                    ok = False
                    break
            if ok and ws:
                syls.extend(ws)
        out["hawaiian_wiki"] = syls
    return out


def load_non_polynesian_comparanda() -> Dict[str, List[str]]:
    """Read-only access to real-world non-Polynesian script comparanda (Linear B,
    Linear Elamite, Middle Egyptian AES) from the sibling Byblos comparanda folder."""
    out: Dict[str, List[str]] = {}
    if not BYBLOS_COMPARANDA.exists():
        return out
    # 1. Linear B syllabified lexicon/words (`linear_b_words.tsv`)
    lb_p = BYBLOS_COMPARANDA / "linear_b_words.tsv"
    if lb_p.exists():
        syls: List[str] = []
        for idx, line in enumerate(lb_p.read_text(encoding="utf-8", errors="ignore").splitlines()):
            if idx == 0 or not line.strip():
                continue
            w = line.split("\t")[0].strip().strip("-*")
            parts = [p for p in w.split("-") if p and not p.startswith("*")]
            syls.extend(parts)
        if len(syls) > 200:
            out["linear_b_syl"] = syls

    # 2. Linear Elamite inscriptions (`linear_elamite_oclei.json`) — real ancient syllabic corpus
    le_p = BYBLOS_COMPARANDA / "linear_elamite_oclei.json"
    if le_p.exists():
        try:
            d = json.loads(le_p.read_text(encoding="utf-8"))
            toks: List[str] = []
            for doc in d:
                for ln in doc.get("lines", []):
                    for ch in ln:
                        if ord(ch) > 0xE000:  # PUA Linear Elamite sign codepoints
                            toks.append(f"LE_{ord(ch):X}")
            if len(toks) > 200:
                out["linear_elamite"] = toks
        except Exception:
            pass

    # 3. Middle Egyptian AES transliterated inscriptions (`middle_egyptian_aes.txt`)
    eg_p = BYBLOS_COMPARANDA / "middle_egyptian_aes.txt"
    if eg_p.exists():
        txt = eg_p.read_text(encoding="utf-8", errors="ignore")
        # Extract Egyptian consonant/root sign-equivalents (word-level / consonantal)
        toks = [t for t in re.split(r"[\s=\-\.,\(\)〈〉]+", txt) if t and len(t) <= 10]
        if len(toks) > 200:
            out["middle_egyptian_words"] = toks
        # Also consonant-character stream
        chars = [ch for ch in txt if ch.isalpha() or ch in "ꜣꜥḥḫẖšṯḏ"]
        if len(chars) > 500:
            out["middle_egyptian_chars"] = chars

    return out


# ---------------------------------------------------------------------------
# Calibrated Synthetic Control Generators (exact length-matched to Rongorongo)
# ---------------------------------------------------------------------------
def make_calibrated_controls(
    rapanui_words_syl: List[List[str]],
    target_lengths: List[int],
    rr_unigram_pool: List[str],
    seed: int = 42,
) -> Dict[str, List[List[str]]]:
    """Generate length-matched calibrated control corpora (one list of 'tablets' per control):
      1. `ctrl_cv_syllabary`: Pure Old Rapa Nui CV syllabary (~50 signs), sliced to exact tablet lengths.
      2. `ctrl_cv_noisy`: Pure Old Rapa Nui CV syllabary with 15% allographic splitting (~65 signs,
         simulating unresolved Barthel graphic variants / ligature noise!).
      3. `ctrl_logosyllabic`: Mixed logosyllabic Old Rapa Nui where top-60 frequent content roots
         (>=2 syllables, non-particles) are encoded as dedicated logograms (40% of content tokens)
         plus CV syllabograms for grammar & complements (~110 signs).
      4. `ctrl_mnemonic_triads`: Non-linguistic Sproat-type mnemonic/ritual cue system (~55 signs):
         structured repeating ritual motifs, genealogical/calendar triads `X Y Z` with fixed
         separators & thematic blocks, WITHOUT true natural-language clause productivity.
      5. `ctrl_zipf_noise`: Exact Rongorongo sign unigram distribution, randomly shuffled per tablet.
    """
    rng = random.Random(seed)
    total_needed = sum(target_lengths)

    # 1. Pure CV syllabary stream from real Old Rapa Nui prose
    flat_cv: List[str] = [s for w in rapanui_words_syl for s in w]
    # Loop cleanly if corpus shorter than needed (our 95 chapters have >>50k syllables!)
    while len(flat_cv) < total_needed + 1000:
        flat_cv.extend(flat_cv)
    start = rng.randint(0, max(0, len(flat_cv) - total_needed - 1))
    cv_stream = flat_cv[start : start + total_needed]

    # 2. Noisy CV syllabary (15% random graphic allograph split on top-15 frequent syllables)
    top15 = [k for k, _ in Counter(cv_stream).most_common(15)]
    top15_set = set(top15)
    cv_noisy_stream = [
        (f"{s}_v2" if (s in top15_set and rng.random() < 0.25) else s)
        for s in cv_stream
    ]

    # 3. Logosyllabic Old Rapa Nui (top-60 content roots -> logograms, rest -> CV)
    word_counts = Counter("".join(w) for w in rapanui_words_syl if len(w) >= 2)
    logo_words = {
        w for w, _ in word_counts.most_common(120)
        if w not in RAPANUI_PARTICLES
    }
    logo_words = set(list(sorted(logo_words))[:60])
    logo_stream: List[str] = []
    idx = 0
    while len(logo_stream) < total_needed:
        w = rapanui_words_syl[idx % len(rapanui_words_syl)]
        idx += 1
        wstr = "".join(w)
        if wstr in logo_words:
            # 70% pure logogram, 30% logogram + final CV phonetic complement (like Egyptian/Maya!)
            logo_stream.append(f"LOGO_{wstr}")
            if rng.random() < 0.30:
                logo_stream.append(w[-1])
        else:
            logo_stream.extend(w)
    logo_stream = logo_stream[:total_needed]

    # 4. Sproat-type non-linguistic mnemonic / ritual cue system (~55 signs)
    # Emulates ceremonial/genealogical/calendar prompts: thematic sections with repeating
    # cue-phrases, fixed delimiters, low productivity, high local motif reuse
    vocab_mn = [f"MN_{i:02d}" for i in range(55)]
    # Zipf-like cue weights
    weights = [1.0 / ((i + 1.5) ** 1.15) for i in range(55)]
    # Pre-generate 35 fixed ritual cue formulas (length 2..6) + 3 delimiter signs
    delims = vocab_mn[:3]
    formulas = [
        rng.choices(vocab_mn[3:], weights=weights[3:], k=rng.randint(2, 5))
        for _ in range(35)
    ]
    mn_stream: List[str] = []
    while len(mn_stream) < total_needed:
        mode = rng.random()
        if mode < 0.45:
            # Repeating motif block (like Sproat's Vinča / Mesoamerican / khipu / calendar cues)
            f = rng.choice(formulas)
            reps = rng.randint(2, 4)
            d = rng.choice(delims)
            for _ in range(reps):
                mn_stream.append(d)
                mn_stream.extend(f)
                if rng.random() < 0.35:
                    mn_stream.append(rng.choices(vocab_mn[3:], weights=weights[3:], k=1)[0])
        elif mode < 0.80:
            # Triad cue X-delim Y Z (non-linguistic paired/triadic list)
            d = delims[0]
            x = rng.choices(vocab_mn[3:20], weights=weights[3:20], k=1)[0]
            y = rng.choices(vocab_mn[3:], weights=weights[3:], k=1)[0]
            z = rng.choices(vocab_mn[3:], weights=weights[3:], k=1)[0]
            mn_stream.extend([x, d, y, z])
        else:
            # Standalone inventory cues
            mn_stream.extend(rng.choices(vocab_mn, weights=weights, k=rng.randint(2, 6)))
    mn_stream = mn_stream[:total_needed]

    # 5. Zipf-shuffled noise (exact unigram distribution of Rongorongo)
    pool = list(rr_unigram_pool)
    while len(pool) < total_needed:
        pool.extend(rr_unigram_pool)
    rng.shuffle(pool)
    zipf_stream = pool[:total_needed]

    def slice_like(stream: List[str]) -> List[List[str]]:
        res = []
        pos = 0
        for L in target_lengths:
            res.append(stream[pos : pos + L])
            pos += L
        return res

    return {
        "ctrl_cv_syllabary": slice_like(cv_stream),
        "ctrl_cv_noisy": slice_like(cv_noisy_stream),
        "ctrl_logosyllabic": slice_like(logo_stream),
        "ctrl_mnemonic_triads": slice_like(mn_stream),
        "ctrl_zipf_noise": slice_like(zipf_stream),
    }
