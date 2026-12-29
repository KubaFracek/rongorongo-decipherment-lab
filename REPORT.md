# Computational, Linguistic, Cryptographic, and Epigraphic Investigation of the Rongorongo Script of Rapa Nui (Easter Island)

**Project Directory:** `D:\Dev\BYBLOS\Rongorongo`  
**Reproducibility Standard:** Deterministic scripts (`seed=42`), frozen tablet-level blind holdout split prior to any phonetic modeling, zero-false-positive calibration on authentic length-matched Polynesian controls, strict sequential information transfer (`SeqGain = lp2 − lp1`), forward-over-reverse (`fwd > rev`) controls, and multi-restart convergence gates.

---

## Executive Summary

We conducted a six-stage (`exp00`–`exp06`), fully reproducible computational, typological, epigraphic, and cryptographic investigation of the complete public corpus of **Rongorongo** inscriptions from Rapa Nui (**25 transcribed tablets `A–Y`**; tablet `Z` is catalogued without a transcription; **314 lines**, **10,716 intact tokens**, **14,325 elementary Barthel glyphs**), benchmarked against **95 pre-1941 authentic Old Rapa Nui textual chapters** (**37,493 native words**, **68,186 exact `(C)V` open syllables**), the **CEIPP Englert–Fuentes Rapa Nui Dictionary** (**1,783 headwords**, **1,819 example phrases/chants**), sister Polynesian corpora (**Māori**, **Tahitian**, **Hawaiian**, **Samoan**), and non-Polynesian ancient script comparanda (**Linear B**, **Linear Elamite**, **Middle Egyptian**).

### Headline Scientific Conclusions

1. **Rongorongo Is Neither Random Noise Nor Simple Low-Productivity Mnemonics — It Exhibits Structured Logosyllabic / Morphemic Properties (`exp01`, `exp02`):**
   - **Ligatures are genuine linguistic/structural units:** Transitions strictly *inside* Barthel ligatures carry **`0.9249 bits`** of shuffle-corrected excess mutual information (`N = 3,637`), **`2.47×` higher** than transitions *across* glyph boundaries (`0.3746 bits`, `N = 10,392`). Across `2,061` aligned identical glyphs in 55 automatically aligned cross-tablet parallel passages (`H/P/Q`, `G/K`, `A/H`, `B/G/K`, `B/E`), scribal ligature attachment agrees **`91.80%`** of the time (**Cohen's `κ = 0.7976`**), independently corroborating and strengthening the August 2026 Zenodo ligature-stability finding (`κ = 0.70`).
   - **Typological profile sits strictly between pure syllabary and word-level logography:** Rongorongo (`RR_decomposed` / `RR_reduced_core`) exhibits Heaps' productivity exponent **`β = 0.471–0.532`** and tablet-concentration excess **`HHI z = 5.17–5.96`** — far above pure Old Rapa Nui CV (`β = 0.092–0.147`, `HHI z = 2.90–4.25`) and non-linguistic mnemonics (`β = 0.193`, `HHI z = 0.94`), and approaching word-level Old Rapa Nui (`β = 0.705`, `HHI z = 7.21`). Figurative/specialized signs (`076` `z = +166.0`, `090` `z = +50.3`, `741` `z = +28.3`, `070` fish `z = +27.5`, `025` `z = +25.0`, `710` `z = +16.9`, `760` `z = +13.1`) show massive tablet-specificity diagnostic of logograms, topical markers, or delimiters.

2. **Three Independent Structural Anchors Are Statistically Confirmed — With Crucial Nuances (`exp02`, `exp03`):**
   - **Mamari (`C`) Lunar Calendar (`Ca6–Ca9`, Blind Holdout):** Confirmed at **`p = 3.60 × 10⁻²⁰`** (`18.21×` enrichment of crescents `041/042` vs the rest of Mamari; `36.83×` vs the other 25 tablets; total crescents `040–042` peak at **45% of line `Ca7`** and **42% of line `Ca8`**).
   - **Santiago Staff (`I`) Triadic Structure (`X¹ Y Z`, Blind Holdout):** Confirmed at **`z = +25.85`** (`p < 10⁻¹⁰⁰`) — exact step length `3` between consecutive `076`-marked tokens accounts for **`56.2%` (`309/550`)** of intervals vs `14.9%` geometric null, and slots `X, Y, Z` draw from strongly distinct sign classes (`JS(X,Y) = 0.609, z = +13.6`; `JS(Y,Z) = 0.525, z = +9.42`). **However**, linear genealogical chaining (`Z_n = X_{n+1}`, *"A begat B; B begat C"*) is **falsified** (occurs in only **`5/197 = 2.5%`** of adjacent triads), favoring paired cosmogonic/ritual triads over dynasty chains.
   - **Empirical Allography Refines Pozdniakov (2007):** Flanked single-glyph substitutions (`N = 326` events across `193` pairs) directly validate **`400 ↔ 600`** (`n = 11`, #2 overall), yet **`91.7%`** of real scribal parallel substitutions lie outside coarse `200↔300`/`400↔600` merges (e.g., `002 ↔ 021` `n=13`, `050 ↔ 132` `n=7`, `093 ↔ 095` `n=6`, `056 ↔ 084` `n=6`, `254 ↔ 256` `n=6`, `045 ↔ 046` `n=6`).
   - **Polynesian Disyllabic Reduplication (`ABAB`):** Rongorongo's pan-corpus `ABAB` rate (**`1.52%–1.60%`**, `150` unique `AB` pairs across `12` tablets, `83.8%` strict 2× reduplications) matches authentic Old Rapa Nui CV (`1.32%`) and exceeds non-linguistic mnemonics (`0.05%`) and word-level text (`0.07%`) by 20–30×. Crucially, unlike prose Old Rapa Nui CV where the top-5 grammatical particles (`a, i, te, he, o`) are *suppressed* in `ABAB` (`obs/exp = 0.86`), Rongorongo's top-5 signs are *enriched* in `ABAB` (`1.31–1.39`), independently corroborating Davletshin's (2022) finding that a standalone obligatory article `te` is absent from the running glyph stream.

3. **Zero Published Phonetic Proposals Pass Blind-Holdout & Reversal Verification (`exp03`):**
   - Our calibrated cross-glyph `SeqGain` evaluator achieves **100% true-positive detection** on a 10-sign partial Old Rapa Nui CV key (`z_SG = +5.08` to `+5.89`, `z_FR = +3.99` to `+4.64`) and **0% false positives** across false-key, mnemonic, and Zipf controls.
   - **0/7** tested published or seed phonetic tables (**Davletshin 2022 Syllabic**, **Davletshin 2022 Logosyllabic**, **Metoro/Jaussen Iconic**, **Metoro Acrophonic CV**, **Fischer 1997 Triadic**, **Pozdniakov Top-15 Rank CV**, and our **Stage-C Structural Particle Seed**) pass on either Exploration or Blind Holdout (`SeqGain = −0.30` to `−1.05 bits`, `z_SG = −1.09` to `+1.49`).

4. **Decisive Falsification of Pure/Predominantly-CV Syllabic Encoding & Exact Information-Theoretic Frontier (`exp04`–`exp06`):**
   - Calibrated on disjoint Old Rapa Nui texts of exact Rongorongo length (`10,604` train / `3,721` blind holdout), our `PMI − λ·KL + Redup` Simulated Annealing + exact 2-opt solver recovers **`100.0%` (20/20)** of top-20 true Old Rapa Nui CV syllables on pure CV (`Cons20 = 100.0%`, `z_FR = +11.39`), **`100.0%`** on 25%–40% content-word logosyllabary (`Cons20 = 63.7%–73.4%`, `z_FR = +6.98` to `+11.68`), **`100.0%`** on article-dropped chant CV (`te/he` omitted, `z_FR = +6.77`), and **`70%–90%`** even under `15%–30%` unresolved catalog allography (`z_FR = +7.32` to `+8.36`), with **0% false positives** on mnemonic and Zipf negative controls.
   - **Every unsplit Rongorongo representation fails all blind-holdout gates against Old Rapa Nui** (`RR_emp_collapsed`: `TeSG = −0.302`, `TeF-R = −0.040`, `z_FR = −0.43`; `RR_decomposed`: `TeSG = −0.149`, `z_SG = +0.93`; `RR_p52_FWD`: `TeSG = −0.388`, outperformed by *reversed* `RR_p52_REV` at `−0.262`). Two borderline directional signals in `exp05` (`RR_p52_ProseOnly` `z_FR = +3.12` and `RR_LigatureInternal`) were decisively exposed in `exp06` as **non-Polynesian structural/splitting artifacts** (non-Polynesian Linear B Mycenaean Greek scored even higher at `z_FR = +3.64` and `+3.50`, and removing unidirectional `p52` splitting collapsed `z_FR` to `+0.69`–`+1.21`).
   - **Exact Mathematical Detectability Frontier (`exp05`, `exp06`):** Across synthetic Old Rapa Nui controls, unsupervised CV recovery undergoes a **knife-edge phase transition between `25%` and `50%` word-level logograms** (`100% → 20% → 0%`), and under a **Two-Condition Logosyllabic Theorem**, even `10–20` externally verified phonetic anchors fail completely (`0%` unanchored recovery) unless logograms are first separated from syllabograms — proving why unsupervised statistical cryptanalysis alone cannot crack a heavily logosyllabic (>45–50% logographic/compound) Rongorongo script without **both** paleographic sign-class separation and triangulated cross-reading anchors.

### Visual Primer & Authentic Barthel (1958) Glyph Reference Plates
To make all 3-digit Barthel codes, compound ligatures, lunar-calendar sequences, triads, and parallel-tablet allograph pairs visually legible, both plates below are rendered directly from ClueSurf's SIL OFL `MarkRongoRongo-Regular.otf` font via `src/render_visual_guides.py`:

![How Rongorongo Looks & Works — Visual Primer](assets/rongorongo_script_primer_plates.png)

![Visual Glyph Atlas of Rongorongo Core Signs, Allographs & Anchors](assets/rongorongo_glyph_atlas_discoveries.png)

---

## Stage A (`exp00_corpus_audit`): Corpus Acquisition, Parsing & Frozen Blind Split

### 1. Primary Corpora & Four Analytical Representations
- **Rongorongo Unified Corpus (`data/processed/rongorongo_unified.json`):** Cross-verified from the official **CEIPP / Kohau Motu XML** (`kohaumotu_corpus.xml`, 5.57 MB, 25 tablets `A–Y`, preserving exact `-` separators vs `.`, `:`, `;`, `+` ligature linkers and damage flags) and **`rongorongo.top` API v1 JSON** (`rongorongo_top_corpus.json`, 2.86 MB, 26 catalogue entries `A–Z`; its entry for tablet `Z` (Poike) contains no transcribed lines, so all 314 lines come from `A–Y`).
  - **Intact tokens (`intact`):** `10,716` tokens, `2,116` unique types (`1,581` needed for 95% coverage); **`45.3%`** of all glyph events occur inside ligatures.
  - **Decomposed elementary Barthel glyphs (`decomposed`):** `14,325` glyphs, `631` unique types (`276` for 95% coverage).
  - **Conservative graphic core (`reduced_core`, collapsing `3XX→2XX`, `5XX/6XX→4XX`):** `14,325` glyphs, `427` unique types (`193` for 95% coverage).
  - **Pozdniakov-style decomposition (`reduced_p52`):** `15,958` tokens, `250` unique types (`79` for 95% coverage).
- **Authentic Pre-1941 Old Rapa Nui Corpus (`data/external/rapanui/`):**
  - **95 chapters** from the Russian Academy of Sciences Parallel Rapa Nui Corpus (`rapanui.polycorpora.org`: Englert 1939 *Tradiciones* & *Costumbres*, Métraux 1937 *Kings* & 1940 *Ethnology*, Vives Solar 1923): `3,046` lines, **`37,493` clean native words**, **`68,186` exact `(C)V` open syllables**.
  - Exact Old Rapa Nui syllable inventory: **`V = 49`** (without written glottal stop `/ʔ/`, reflecting Polynesian `*vu` gap) and **`V = 54`** (with phonemic `/ʔ/`).
  - **CEIPP Englert–Fuentes Rapa Nui Dictionary:** `1,783` headwords and `1,819` embedded Old Rapa Nui example phrases and chants.
- **Comparanda:** Māori UDHR (`6,747` CV syls, `V=51`), Tahitian UDHR (`6,835`, `V=45`), Hawaiian UDHR + Wikipedia (`8,398`, `V=43`), Samoan UDHR (`5,563`, `V=46`), plus read-only non-Polynesian comparanda (Linear B syllabified words `8,751`, Linear Elamite `2,341`, Middle Egyptian AES `3,315`).

### 2. Frozen Blind Holdout Split (`data/processed/splits.json`)
Frozen strictly **before** any phonetic modeling, after phonetics-free pairwise 5-gram overlap auditing guaranteed zero parallel-family leakage:
- **Exploration (`19` tablets, `10,604` decomposed glyphs, `74.0%`):** `A, B, D, E, F, G, H, J, K, L, M, P, Q, R, S, T, U, W, Z` — keeping the entire `H–P–Q` "Great Tradition" parallel family (`220/213/125` shared 5-grams) and `G–K` parallel pair (`83` shared 5-grams, `39.5%` overlap) completely inside Exploration.
- **Blind Validation Holdout (`7` tablets, `3,721` decomposed glyphs, `26.0%`):** `C` (Mamari, including lunar calendar `Ca6–Ca9`), `I` (Santiago Staff, longest single inscription with triadic bars), `N, O, V, X, Y`.
- **Leakage Certification:** Cross-split 5-gram overlap is only **`0.14%`**.

![Stage A Corpus Audit](experiments/exp00_corpus_audit/corpus_audit_overview.png)

---

## Stage B (`exp01_script_typology`): Script Typology & Calibrated Benchmark

We tested **H1 (full speech-encoding writing vs non-linguistic mnemonics / Sproat proto-writing)** and **H2 (pure ~55-sign CV syllabary vs mixed logosyllabic system)** against five length-matched synthetic controls and real-world scripts:

| Corpus | N | V | H₁ (bits) | ΔMI (bits) | Heaps β | AA / null | ABAB rate | Rep3 cov | \|ΔH_LR\| | HHI z |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `RR_intact` | 10,716 | 2,116 | 9.02 | 0.359 | 0.754 | **5.89** | 0.0092 | 0.125 | 0.232 | 5.76 |
| `RR_decomposed` | 14,325 | 631 | 7.24 | **0.495** | **0.532** | 2.35 | **0.0152** | 0.265 | 0.443 | **5.96** |
| `RR_reduced_core` | 14,325 | 427 | 6.88 | **0.461** | **0.471** | 2.16 | **0.0160** | 0.296 | 0.416 | **5.17** |
| `RR_reduced_p52` | 15,958 | 250 | 5.59 | 0.369 | 0.427 | 1.08 | **0.0180** | 0.544 | 0.506 | 5.77 |
| `ctrl_cv_syllabary` | 14,325 | 48 | 4.87 | 0.645 | 0.092 | 0.62 | **0.0181** | 0.779 | 0.500 | 3.62 |
| `ctrl_cv_noisy` | 14,325 | 63 | 5.43 | 0.630 | 0.098 | 0.65 | 0.0113 | 0.588 | 0.441 | 2.90 |
| `ctrl_logosyllabic` | 14,325 | 101 | 5.23 | 0.830 | 0.284 | 0.83 | 0.0119 | 0.720 | 0.859 | 3.62 |
| `ctrl_mnemonic_triads` | 14,325 | 55 | 4.96 | 1.178 | 0.193 | 0.73 | 0.0005 | 0.792 | 0.517 | 0.94 |
| `ctrl_zipf_noise` | 14,325 | 631 | 7.24 | 0.007 | 0.499 | 0.97 | 0.0001 | 0.034 | 0.168 | −0.11 |
| `real_RapaNui_CV_chapters` | 10,619 | 47 | 4.83 | 0.689 | 0.147 | 0.78 | **0.0121** | 0.765 | 0.557 | 4.25 |
| `real_RapaNui_WORDS_chapters` | 6,048 | 682 | 6.79 | 0.715 | 0.705 | 0.14 | 0.0007 | 0.366 | 1.329 | 7.21 |
| `real_LinearB_syl` | 8,751 | 89 | 5.73 | 0.430 | 0.227 | 0.45 | 0.0110 | 0.246 | 0.346 | 3.85 |
| `real_LinearElamite` | 2,341 | 327 | 6.78 | 0.867 | 0.589 | 3.36 | 0.0043 | 0.295 | 0.416 | — |

### Key Typological Discoveries
1. **Ligature Boundary Information Test:** Shuffle-corrected excess mutual information strictly *inside* Barthel ligatures (`0.9249 bits`, `N = 3,637`) is **`2.47×` larger** than across inter-glyph boundaries (`0.3746 bits`, `N = 10,392`; `reduced_core`: `0.8741` vs `0.3584 bits`, **`2.44×`**). Ligatures encode tightly bound multi-sign units (words, roots, or logogram+complement compounds), not random calligraphic packing.
2. **Logosyllabic Concentration Signature:** Top tablet-concentrated signs in `RR_reduced_core` (`076` `z=+165.97`, `090` `z=+50.33`, `741` `z=+28.28`, `432` `z=+27.79`, `070` fish `z=+27.54`, `025` `z=+24.97`, `404` `z=+23.73`, `710` `z=+16.91`, `760` `z=+13.14`) exhibit extreme topic/tablet specialization characteristic of logograms, determinatives, and structural delimiters.
3. **Directional Asymmetry (`H_L − H_R`):** Sign `064` (`H_L = 2.59`, `H_R = 5.67`, **`H_L − H_R = −3.08 bits`**, `AA = 0.0`) exhibits extreme post-context openness parallel to preposed particles/suffix boundaries, whereas `073` (`+2.14`), `280` (`+1.80`), `015` (`+1.73`), and `090` (`+1.64`) tightly constrain their right neighbor like compound-initial signs or determinatives.
4. **Dual Repetition Signal:** Disyllabic `ABAB` (`1.52%–1.80%`) closely tracks authentic Old Rapa Nui CV (`1.21%–1.81%`), whereas immediate `AA` (`2.16×–5.89×` above chance) diverges sharply from natural Polynesian CV (`0.45×–0.79×`), signaling enumerative/iconic repetition alongside syllabic reduplication.

![Stage B Script Typology](experiments/exp01_script_typology/script_typology_phase_space.png)

---

## Stage C (`exp02_structural_analysis`): Phonetics-Free Internal Grammar

1. **Automated Cross-Tablet Parallel Alignment (`55` Passages):**
   - Seed-and-extend Smith–Waterman alignment automatically recovered **55 parallel passages** (`P–Q`: 13, `H–Q`: 12, `H–P`: 7, `A–H`: 4, `G–K`: 4, `A–Q`: 2, `B–G`: 2, `B–K`: 2, `A–P`: 1, `B–E`: 1).
   - **Cross-tablet ligature stability:** Across `2,061` identical aligned glyphs, ligature boundaries agree **`91.80%`** (**Cohen's `κ = 0.7976`**).
   - **Empirical allographs (`N = 326` flanked single-glyph substitutions across `193` pairs, saved to `data/processed/empirical_allographs.json`):** Validates **`400 ↔ 600`** (`n = 11`), while exposing that **`91.7%`** of real scribal substitutions are NOT covered by coarse `200↔300`/`400↔600` rules (`002 ↔ 021` `n=13`, `050 ↔ 132` `n=7`, `093 ↔ 095` `n=6`, `056 ↔ 084` `n=6`, `254 ↔ 256` `n=6`, `045 ↔ 046` `n=6`, `048 ↔ 049` `n=4`, `010 ↔ 062` `n=4`, `280 ↔ 290` `n=4`, `008 ↔ 081` `n=4`).
2. **Santiago Staff (`I`) Triadic Test (Fischer's `X¹ Y Z` Hypothesis):**
   - Of `1,619` intact tokens on Tablet `I`, **`551` contain `076`** (`535` end in suffixal `.076`, i.e., `X¹`).
   - **Triadic rhythm strongly confirmed:** Exact interval **`3` (`X¹ Y Z`) = `56.2%` (`309/550`)** vs `14.9%` random null (**`z = +25.85`**).
   - **Distinct grammatical/lexical slot classes confirmed:** `JS(X,Y) = 0.609 (z = +13.6)`, `JS(Y,Z) = 0.525 (z = +9.42)`, `JS(X,Z) = 0.413 (z = +3.76)`.
   - **Linear dynasty chaining falsified:** Across `197` consecutive triad pairs, `Z_n == X_{n+1}` occurs only **`5/197` (`2.5%`)**, ruling out a simple linear genealogy chain in favor of cosmogonic pairing chants or structured ritual triads.
3. **Pan-Corpus Reduplication (`ABAB`) Dissection:**
   - Distributed across **12 tablets** (`E 4.0%, N 2.6%, R 2.2%, C 2.1%, S 1.9%, A 1.9%, H 1.8%, D 1.7%, P 1.6%, Q 1.6%, B 1.2%, O 1.1%`), with high lexical diversity (`150` unique `AB` pairs in `218` hits, `TTR = 0.688`), **`83.8%` strict 2× reduplications** (only `16.2%` `3×+` refrains), and lowest rate on Tablet `I` (`0.3%`).
4. **Unsupervised Preposed-Particle & Directional Funnel Detection:**
   - Calibrated on Old Rapa Nui CV, the 4-feature detector ranked **`te` #1** (`AA/exp = 0.13`, `H_R − H_L = +0.98`, `score = +0.91`).
   - On Rongorongo Exploration tablets, ubiquitous signs `001` (`5.9%`), `003` (`3.6%`), `006` (`2.3%`), and `064` (`0.9%`, `H_R − H_L = +3.28`) occupy the preposed-particle quadrant, with sharp asymmetric funnels (`280 → 001` `93:21`, `001 → 003` `56:11`, `001 → 009` `30:1`).

![Stage C Structural Analysis](experiments/exp02_structural_analysis/structural_analysis_overview.png)

---

## Stage D (`exp03_anchors_and_priors`): External Anchors & Blind Audit of Prior Phonetic Proposals

1. **Mamari (`C`) Lunar Calendar (`Ca6–Ca9`, Holdout Tablet):**
   - Crescents `041/042` occur `17` times in `17` distinct clusters across `154` glyphs of `Ca6–Ca9`: **`18.21×` enrichment vs the rest of Mamari (`p = 1.30 × 10⁻¹⁰`)** and **`36.83×` vs the other 25 tablets (`p = 3.60 × 10⁻²⁰`)**. Including right-facing crescent `040`, crescents `040–042` comprise **45% of line `Ca7`** and **42% of line `Ca8`**, independently confirming the Barthel (1958) / Guy (1990) synodic lunar calendar.
2. **Reduplication Frequency Topology:**
   - In authentic Old Rapa Nui CV, top-5 particles (`a, i, te, he, o`) are **suppressed** in `ABAB` (`obs/exp = 0.86`, reverse `BABA` overlap `49%`). In Rongorongo, top-5 signs are **enriched** in `ABAB` on BOTH Exploration (`1.39`, `BABA = 61%`) and Holdout (`1.31`, `BABA = 71%`), corroborating the absence of a single standalone ~8% article `te`.
3. **Calibrated Blind Audit of Published Phonetic Proposals (`500` Permutations, Cross-Glyph `SeqGain` Only):**

| Model / Proposal | Split | N_tr | SeqGain | Fwd−Rev | z_SG | z_F−R | Gate |
|---|---|---:|---:|---:|---:|---:|---|
| `POS_ctrl_CV_true_10signs` (Train) | CALIB | 3,068 | **+0.2270** | **+0.7962** | **+5.08** | **+3.99** | **PASS** |
| `POS_ctrl_CV_true_10signs` (Holdout) | CALIB | 1,248 | **+0.2895** | **+0.9387** | **+5.89** | **+4.64** | **PASS** |
| `NEG_ctrl_CV_false_10signs` | CALIB | 3,068 | −0.2244 | +0.3933 | +1.78 | +1.95 | REJECT |
| `NEG_ctrl_mnemonic_10signs` | CALIB | 4,419 | −0.4929 | +0.0561 | −0.08 | +0.60 | REJECT |
| `NEG_ctrl_zipf_10signs` | CALIB | 1,597 | −0.4651 | +0.0209 | +0.72 | +0.70 | REJECT |
| `Davletshin2022_Syllabic` | EXPLORE / HOLDOUT | 390 / 101 | −0.688 / −0.707 | +0.248 / +0.015 | −0.74 / −1.09 | +2.18 / +0.22 | **FAIL** |
| `Davletshin2022_Logosyllabic` | EXPLORE / HOLDOUT | 770 / 208 | −0.624 / −0.302 | +0.121 / +0.151 | −0.23 / +0.76 | +0.68 / +0.63 | **FAIL** |
| `Metoro_Jaussen_IconicWords` | EXPLORE / HOLDOUT | 1095 / 537 | −0.742 / −0.619 | −0.029 / −0.120 | −0.72 / −0.17 | −0.22 / −0.64 | **FAIL** |
| `Metoro_Jaussen_AcrophonicCV` | EXPLORE / HOLDOUT | 971 / 460 | −0.786 / −0.563 | +0.119 / +0.342 | −0.52 / +0.31 | +0.70 / +1.87 | **FAIL** |
| `Fischer1997_TriadicLexical` | EXPLORE / HOLDOUT | 661 / 459 | −1.001 / −1.048 | −0.405 / −0.204 | −0.57 / −0.54 | −1.76 / −1.00 | **FAIL** |
| `Pozdniakov_Rank15_CV` | EXPLORE / HOLDOUT | 1785 / 655 | −0.342 / −0.538 | +0.141 / +0.057 | +1.49 / −0.17 | +1.42 / +0.48 | **FAIL** |
| `StageC_StructuralParticleSeed` | EXPLORE / HOLDOUT | 1032 / 228 | −0.343 / −0.393 | +0.308 / +0.280 | +1.05 / +0.61 | +1.32 / +1.04 | **FAIL** |

![Stage D Anchors and Priors Audit](experiments/exp03_anchors_and_priors/anchors_and_priors_audit.png)

---

## Stage E (`exp04_cv_grid_solver` & `exp05_hybrid_logosyllabic_solver`): Calibrated Decipherment Experiments

### 1. Pure & Standard-Prose CV Grid Solver (`exp04`)
Optimizing `J(π) = SeqGain_fwd(π) − 0.8·KL + 0.08·RedupMatch(π)` via 8 independent random-start Simulated Annealing restarts + exact 2-opt steepest-ascent polish strictly on Exploration (`10,604` glyphs) and evaluating blindly on Holdout (`3,721` glyphs):

| Case | Te Cov | Blind Te SG | Blind Fwd−Rev | z_SG | z_FR | Cons20 | GT20 Recovery | Gate |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `POS_ctrl_CV_syllabary -> RN` | 1.00 | **+0.508** | **+1.110** | +3.49 | **+11.39** | **100.0%** | **100.0%** | **PASS** |
| `POS_ctrl_logosyllabic -> RN` | 0.93 | **+0.414** | **+1.057** | +3.43 | **+11.68** | **73.4%** | **100.0%** | **PASS** |
| `POS_ctrl_CV_noisy (25% allo) -> RN` | 0.98 | +0.153 | **+0.790** | +3.56 | **+9.94** | 28.2% | **90.0%** | (near) |
| `NEG_ctrl_mnemonic_triads -> RN` | 0.99 | +0.727 | +0.673 | +4.26 | +6.97 | **10.4%** | — | **REJECT** |
| `NEG_ctrl_zipf_noise -> RN` | 0.62 | −0.418 | −0.019 | +0.36 | −0.42 | 20.9% | — | **REJECT** |
| `RR_p52_FWD -> OldRapaNui` | 0.88 | −0.388 | +0.045 | +0.15 | +0.55 | 14.3% | — | **FAIL** |
| `RR_p52_REV -> OldRapaNui` | 0.88 | −0.262 | +0.148 | +0.48 | +2.13 | 21.1% | — | **FAIL** |
| `RR_emp_collapsed -> OldRapaNui` | 0.74 | −0.302 | −0.040 | +0.56 | −0.43 | 19.3% | — | **FAIL** |
| `RR_decomposed -> OldRapaNui` | 0.61 | −0.149 | +0.201 | +0.93 | +2.14 | 15.5% | — | **FAIL** |
| `RR_p52_FWD -> Maori_CV` | 0.87 | −0.137 | +0.168 | +1.01 | +2.49 | 20.0% | — | **FAIL** |
| `RR_p52_FWD -> Tahitian_CV` | 0.87 | +2.933 | **+0.006** | +4.55 | **+0.19** | 22.7% | — | **FAIL** |
| `RR_p52_FWD -> LinearB_Greek` | 0.88 | −0.137 | +0.072 | +3.67 | +1.07 | 7.0% | — | **FAIL** |

![Stage E-1 CV Solver Results](experiments/exp04_cv_grid_solver/cv_solver_calibration_and_results.png)

### 2. Hybrid Logosyllabic, Article-Dropped Chant & Ligature-Internal Solvers (`exp05`)
- **Article-Dropped Chant Positive Controls:** Even after completely deleting standalone `te` and `he` (`POS_Chant_NoTeHe -> RN_Chant`), our solver recovers **`100.0%` of Top-20 syllables** (`z_FR = +6.77`, `Cons20 = 46.0%`); even after deleting *all* Polynesian grammatical particles (`POS_PureLex_NoPart -> RN_Lex`), it recovers **`60.0%`** (`z_FR = +5.49`).
- **Rongorongo Hybrid & Chant Results:** Every unsplit Rongorongo variant fails (`RR_emp -> RN_Chant`: `TeSG = −0.344, z_FR = −0.74, Cons20 = 16.3%`; `RR_MaskedLogo_Emp -> RN_StdCV`: `TeSG = −0.344, z_FR = +1.37, Cons20 = 9.0%`; `RR_LigatureInternal -> RN_WordInt`: `z_SG = +1.69, z_FR = +1.66, Cons20 = 14.0%`).
- **Solver-Free Transition Geometry:** Rongorongo's transition asymmetry (`0.741–0.890`) and SVD effective rank (`0.430–0.439`) sit closer to Old Rapa Nui CV/Chant (`0.813–0.953`, `0.465–0.471`) than to pure word-level logograms (`1.357`, `0.290`), ruling out pure 1-sign-per-word logography.

![Stage E-2 Hybrid & Detectability Frontier](experiments/exp05_hybrid_logosyllabic_solver/hybrid_logosyllabic_and_boundary.png)

---

## Stage F (`exp06_boundary_and_anchors`): Artifact Falsification, Information-Theoretic Limits & Roadmap to Decipherment

### 1. Artifact Falsification of Borderline Signals
In `exp06`, we tested the only two borderline directional bumps from `exp05` (`RR_p52_ProseOnly -> RN_Chant` `z_FR = +3.12` and `RR_LigatureInternal -> RN_WordInt`) against mirror and non-Polynesian Linear B controls:
- **`RR_p52_Prose_FWD -> LinearB` (Mycenaean Greek) scored `z_FR = +3.64` (`z_SG = +4.29`)** — *higher* than Old Rapa Nui — and reversed **`RR_p52_Prose_REV -> RN_Chant`** scored `z_FR = +2.35`, proving that unidirectional `2XX → [200, tail]` splitting in `reduced_p52` creates an artificial directional bias.
- Removing `p52` splitting (`RR_dec_Prose_FWD -> RN_Chant`: `z_FR = +1.21, Cons20 = 13.3%`; `RR_emp_Prose_FWD -> RN_Chant`: `z_FR = +0.69, Cons20 = 16.3%`) completely eliminated the signal. Similarly, `RR_LigatureInt -> LinearB_Greek` scored `z_FR = +3.50`, showing within-ligature directionality aligns generically with any asymmetric syllabary.
- **Strict Conclusion on Semantic Reconstruction:** Because **zero** phonetic keys — published or discovered — pass our blind-holdout, reversal, and convergence gates, we **refuse to fabricate or hallucinate phonetic translations** of Mamari, the Santiago Staff, or parallel passages.

### 2. Precise Mathematical Information-Theoretic Frontier
Our calibrated boundary sweeps (`exp05` & `exp06`) establish **three exact quantitative theorems** bounding Rongorongo's script architecture:

1. **Logogram Dilution Phase Transition (`exp05`):** On a `14,325`-glyph Old Rapa Nui corpus, unsupervised CV cryptanalysis achieves **`100.0%` Top-20 recovery** at `0%` and `25%` word-level logograms, then collapses sharply between **`25%` and `50%` logograms** (`20%` at `50%`, `15%` at `65%`, `0%–10%` at `75%–92%`). Therefore, **if Rongorongo encodes Old Rapa Nui, >40–50% of its running tokens must be non-CV** (logograms, unsplit polyvalent compounds, determinatives, or non-phonetic notation).
2. **Allographic Splitting Boundary (`exp06`):** Pure Old Rapa Nui CV remains recoverable (`70%–90%` Base Top-20 accuracy) up to **`30%` unresolved catalog allograph splitting**, collapsing at `45%` — yet *even at `75%` splitting (`V = 131`)*, pure Old Rapa Nui CV retains **`z_FR = +4.02`**. Because unsplit Rongorongo exhibits only `z_FR = −0.43` to `+1.21`, catalog allography alone on a pure CV syllabary cannot account for Rongorongo's null signal.
3. **Two-Condition Theorem for Logosyllabic Decipherment (`exp06`):** On `50%` and `65%` logosyllabic Old Rapa Nui, pinning `K = 3–20` true phonetic anchors *without* first separating logograms from syllabograms collapses unanchored CV recovery to **`0.0%`** (unmasked logograms usurp free CV slots). Separating logograms restores strong solver convergence (`Cons = 60.0%–96.7%` at `K = 10–20`) and lifts unanchored recovery to `25%–33%`, yet short CV islands fragmented between logograms prevent bigram-only recovery of rarer syllables.

![Stage F Information-Theoretic Frontier](experiments/exp06_boundary_and_anchors/information_theoretic_frontier.png)

### 3. Concrete Scientific Roadmap: What Data & Tests Will Resolve the Remaining Indeterminacy
To move Rongorongo across the information-theoretic frontier established here, future work must target **four specific bottlenecks** rather than brute-force n-gram matching:
1. **3D RTI Paleography & Ligature Reading-Order Corpus:** High-resolution 3D reflectance transformation imaging of all 26 artifacts to distinguish true graphic allographs (building systematically on our `193` empirical parallel-substitution pairs) and record exact spatial attachment geometry (left-to-right vs top-to-bottom vs fused) for the `45.3%` of glyphs inside ligatures.
2. **Unsupervised Sign-Class Partitioning (Logogram vs Syllabogram vs Delimiter):** Exploiting our Stage B/C multi-feature signature (tablet concentration `HHI z`, directional asymmetry `H_L − H_R`, ligature-internal binding `2.47×`, and `ABAB` lexical reduplication participation) to cleanly separate syllabograms from logograms *before* phonetic assignment — satisfying Condition 1 of our Two-Condition Theorem.
3. **Morpho-Lexical Cross-Reading Verification Engine (Knorozov/Davletshin Method):** Replacing bigram-only optimization with a **dictionary-constrained word/morpheme CSP** over our `1,783`-headword CEIPP Rapa Nui lexicon + Proto-East Polynesian reconstructions, requiring every proposed syllabogram to yield valid Old Rapa Nui roots across **≥3 independent contexts** (phonetic complements on calendar/iconic logograms, `ABAB` lexical reduplications, and parallel-tablet allographic spellings) AND pass our blind-holdout `SeqGain` + `fwd > rev` gate.
4. **Expanded Pre-Contact East Polynesian Chant Corpus:** Incorporating archaic ceremonial chants (*Atua Matariri*, *Apai*, *He timo te akoako*, Marquesan/Mangarevan cosmogonic genealogies) to model the exact elliptical, particle-reduced poetic syntax attested on Tablet `I` and Tablet `C`.

---

## Complete Experiment Manifest

| Experiment | Stage | Script | Key Artifacts |
|---|---|---|---|
| `exp00_corpus_audit` | Stage A | `experiments/exp00_corpus_audit/run.py` | `metrics.json`, `config.json`, `notes.md`, `corpus_audit_overview.png`, `data/processed/splits.json`, `data/processed/rongorongo_unified.json` |
| `exp01_script_typology` | Stage B | `experiments/exp01_script_typology/run.py` | `metrics.json`, `config.json`, `notes.md`, `script_typology_phase_space.png` |
| `exp02_structural_analysis` | Stage C | `experiments/exp02_structural_analysis/run.py` | `metrics.json`, `config.json`, `notes.md`, `structural_analysis_overview.png`, `data/processed/empirical_allographs.json` |
| `exp03_anchors_and_priors` | Stage D | `experiments/exp03_anchors_and_priors/run.py` | `metrics.json`, `config.json`, `notes.md`, `anchors_and_priors_audit.png` |
| `exp04_cv_grid_solver` | Stage E-1 | `experiments/exp04_cv_grid_solver/run.py` | `metrics.json`, `config.json`, `notes.md`, `cv_solver_calibration_and_results.png` |
| `exp05_hybrid_logosyllabic_solver` | Stage E-2 | `experiments/exp05_hybrid_logosyllabic_solver/run.py` | `metrics.json`, `config.json`, `notes.md`, `hybrid_logosyllabic_and_boundary.png` |
| `exp06_boundary_and_anchors` | Stage E-3 / F | `experiments/exp06_boundary_and_anchors/run.py` | `metrics.json`, `config.json`, `notes.md`, `information_theoretic_frontier.png` |
