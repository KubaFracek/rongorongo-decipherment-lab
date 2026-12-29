# Experiment 00 (Stage A): Corpus Audit & Frozen Blind Holdout Split

## Primary Corpora Acquired & Verified
1. **Rongorongo Primary Corpus (`data/external/rongorongo/`):**
   - **CEIPP / Kohau Motu XML** (`kohaumotu_corpus.xml`, 5.57 MB): 25 tablets (`A–Y`) with exact Barthel/CEIPP codes, damage flags (`!`, `?`, `000`, `999`), and explicit ligature linkers (`-` separator vs `.`, `:`, `;`, `+` fused/vertical ligatures).
   - **rongorongo.top API v1 JSON** (`rongorongo_top_corpus.json`, 2.86 MB): 26 catalogue entries (`A–Z`; the entry for tablet `Z` (Poike) has no transcribed lines) with explicit `ligature_glyphs` decompositions.
   - **Unified Corpus (`data/processed/rongorongo_unified.json`):** 25 transcribed tablets (`A–Y`; `Z` is an empty placeholder), **314 lines**, **10,716 intact tokens** (`2,116` unique), **14,325 elementary Barthel glyphs** (`631` unique; `45.3%` of glyph events occur inside ligatures!), **427** types under conservative core reduction (`3XX→2XX`, `5XX/6XX→4XX`), and **15,958** tokens (`250` unique, 95% coverage in `79` signs) under aggressive Pozdniakov-style decomposition (`reduced_p52`).
2. **Authentic Pre-1941 Old Rapa Nui Corpus (`data/external/rapanui/`):**
   - **Parallel Rapa Nui Corpus** (`rapanui.polycorpora.org`): **95 chapters** (Englert 1939 *Tradiciones* & *Costumbres*, Métraux 1937 *Kings* & 1940 *Ethnology*, Vives Solar 1923), **3,046 lines**, **37,493** clean native words, **68,186** exact `(C)V` open syllables.
   - Exact Old Rapa Nui syllable inventory: **`V = 49`** (without written glottal stop) and **`V = 54`** (with phonemic glottal stop `/ʔ/`) — directly confirming the ~50–55 CV syllabary target space.
   - **CEIPP Englert-Fuentes Rapa Nui Dictionary** (`dict_dictionary_complete.html`, 478 KB): **1,783 headwords** and **1,819 authentic Old Rapa Nui example phrases/chants**.
3. **Polynesian & Non-Polynesian Comparanda:**
   - Sister Polynesian CV corpora: Māori (`6,747` CV syls, `V=51`), Tahitian (`6,835`, `V=45`), Hawaiian (`5,021 + 3,377`, `V=43`), Samoan (`5,563`, `V=46`).
   - Non-Polynesian real-world script comparanda (read-only): Linear B syllabified words, Linear Elamite inscriptions, Middle Egyptian AES inscriptions.

## Frozen Blind Holdout Split (`data/processed/splits.json`)
Frozen strictly **before** any phonetic modeling or key search, after phonetics-free 5-gram cross-tablet overlap verification:
- **Exploration (`19` tablets, `10,604` glyphs, `74.0%`):** `A, B, D, E, F, G, H, J, K, L, M, P, Q, R, S, T, U, W, Z` — keeps the entire `H-P-Q` "Great Tradition" parallel family (`220/213/125` shared 5-grams) and `G-K` parallel pair (`83` shared 5-grams, `39.5%` overlap) completely intact inside exploration.
- **Blind Validation Holdout (`7` tablets, `3,721` glyphs, `26.0%`):** `C` (Mamari, including lunar calendar `Ca6–Ca9`), `I` (Santiago Staff, longest single inscription with triadic bars), `N, O, V, X, Y`.
- **Leakage Certification:** Cross-split 5-gram overlap is only **`0.14%`**.

## Key Initial Observation (Pre-Phonetic)
Even after decomposing all Barthel ligatures (`14,325` glyphs), `631` distinct 3-digit Barthel codes remain (`276` signs needed for 95% coverage), vastly larger than Old Rapa Nui's `49–54` open `(C)V` syllables. Even after aggressive Pozdniakov-style splitting (`reduced_p52`), `79` signs are needed for 95% coverage and the top-2 classes (`200`, `400`) jump to `12.1%` and `11.8%`. Testing whether this heavy tail reflects massive allography, a logosyllabic mixed system, or non-linguistic/mnemonic encoding is the direct subject of **Stage B (`exp01`)** and **Stage C (`exp02`)**.
