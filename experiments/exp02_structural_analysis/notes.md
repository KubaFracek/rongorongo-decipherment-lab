# Experiment 02 (Stage C): Phonetics-Free Structural & Internal Grammar Analysis

All four analyses in `exp02` are strictly **phonetics-free** (zero phonetic assumptions).

## 1. Automated Cross-Tablet Parallel Alignment & Empirical Allographs
- Seed-and-extend Smith-Waterman alignment discovered **55 high-scoring parallel passages** across the corpus (`P-Q`: 13, `H-Q`: 12, `H-P`: 7, `A-H`: 4, `G-K`: 4, `A-Q`: 2, `B-G`: 2, `B-K`: 2, `A-P`: 1, `B-E`: 1, plus minor parallels).
- **Parallel Ligature Stability:** Across `2,061` aligned identical glyphs on parallel tablets, ligature attachment agrees **`91.80%`** of the time (**Cohen's `κ = 0.7976`**), independently confirming and exceeding the Aug 2026 Zenodo finding (`κ = 0.70`) that ligatures are stable structural/linguistic units rather than arbitrary calligraphic packing.
- **Empirical Allograph Discovery (`N = 326` flanked single-glyph substitutions across `193` pairs):**
  - Confirms Pozdniakov's avian pair **`400 ↔ 600`** (`n = 11`, #2 overall), while revealing that **91.7%** of real scribal parallel substitutions are NOT covered by `200↔300`/`400↔600` alone — instead, scribes systematically interchange visually/structurally linked Barthel codes such as **`002 ↔ 021` (`n=13`)**, **`050 ↔ 132` (`n=7`)**, **`093 ↔ 095` (`n=6`)**, **`056 ↔ 084` (`n=6`)**, **`254 ↔ 256` (`n=6`)**, **`045 ↔ 046` (`n=6`)**, **`048 ↔ 049` (`n=4`)**, **`010 ↔ 062` (`n=4`)**, **`280 ↔ 290` (`n=4`)**, and **`008 ↔ 081` (`n=4`)**. Saved to `data/processed/empirical_allographs.json`.

## 2. Santiago Staff (`I`) `076` Segmentation — Statistical Audit of Fischer's `X¹ Y Z` Triads
- On Tablet `I` (`1,619` intact tokens), **`551` tokens contain sign `076`** (`535` end in suffixal `.076`, i.e., `X¹`).
- **Triadic Periodicity Confirmed (`z = +25.85`):** Exact step length **`3` (`X¹ Y Z`)** accounts for **`56.2%` (`309/550`)** of all inter-`076` intervals vs `14.9%` geometric null (`z = +25.85`, `p < 10^{-100}`).
- **Positional Grammatical/Semantic Distinctness Confirmed:** The three triad slots `X`, `Y`, `Z` draw from strongly distinct sign distributions (`JS(X,Y) = 0.609, z = +13.6`; `JS(Y,Z) = 0.525, z = +9.42`; `JS(X,Z) = 0.413, z = +3.76`).
- **Linear Genealogical Chaining Falsified:** Across `197` consecutive triad pairs, direct genealogical chaining (`Z_n == X_{n+1}`, *"A begat B; B begat C"*) occurs only **`5/197` (`2.5%`)**, and identical `X` repetition (`X_n == X_{n+1}`) only **`5/197` (`2.5%`)**. Thus Tablet `I` encodes structured 3-slot formulas `X¹ Y Z` (consistent with cosmogonic pairing lists like *Atua Matariri* or ritual triads), **not** a linear dynasty chain.

## 3. Polynesian Disyllabic Reduplication (`ABAB`) Dissection
- Rongorongo (`reduced_core`) contains **`218` `ABAB` events** spanning **`150` unique `AB` pairs** (`TTR = 0.688`), distributed across **12 independent tablets** (`E 4.0%, N 2.6%, R 2.2%, C 2.1%, S 1.9%, A 1.9%, H 1.8%, D 1.7%, P 1.6%, Q 1.6%, B 1.2%, O 1.1%`) at a corpus rate (`1.52%–1.60%`) closely matching authentic Old Rapa Nui CV (`1.32%`, `63.8%` word-internal lexical reduplications like *riva-riva, rake-rake, nui-nui, iti-iti, make-make*).
- Importantly, **`83.8%`** of Rongorongo `ABAB` hits are **strict 2× reduplications** (only `16.2%` belong to `3×+` periodic refrains vs `2.8%` in Old Rapa Nui CV), and Tablet `I` (the triad-heavy Staff) has the *lowest* `ABAB` rate (`0.3%`), proving `ABAB` is a genuine pan-corpus prose feature rather than an artifact of Tablet `I` or `C` alone.

## 4. Unsupervised Polynesian Functional Particle & Directional Funnel Detection
- Calibrated on Old Rapa Nui CV, our 4-feature preposed-particle detector ranks **`te` #1** (`AA/exp = 0.13`, `H_R - H_L = +0.98`, `score = +0.91`), cleanly separating preposed grammatical particles (`te, ka, he`) from lexical syllables.
- On Rongorongo **Exploration** tablets, high-frequency ubiquitous signs **`001` (`5.9%`, `AA/exp=0.61`, `H_R-H_L=+0.19`)**, **`003` (`3.6%`, `AA/exp=0.88`, `H_R-H_L=+0.62`)**, **`006` (`2.3%`, `H_R-H_L=+0.36`)**, and **`064` (`AA/exp=0.00`, `H_R-H_L=+3.28`)** occupy the exact Polynesian preposed-particle quadrant, while strong directional funnels (`280 → 001` `93:21`, `001 → 003` `56:11`, `001 → 009` `30:1`) expose rigid multi-sign syntactic/compound templates.
