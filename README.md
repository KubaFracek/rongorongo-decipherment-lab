# Rongorongo Computational Decipherment & Epigraphic Research Lab

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](requirements.txt)
[![Reproducible Seed](https://img.shields.io/badge/seed-42-brightgreen.svg)](data/processed/splits.json)
[![Experiments](https://img.shields.io/badge/experiments-exp00--exp06-orange.svg)](experiments/)
[![License: MIT](https://img.shields.io/badge/code%20license-MIT-lightgrey.svg)](LICENSE)
[![CI](https://github.com/KubaFracek/rongorongo-decipherment-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/KubaFracek/rongorongo-decipherment-lab/actions/workflows/ci.yml)
[![Cite this repository](https://img.shields.io/badge/cite-CITATION.cff-9cf.svg)](CITATION.cff)

A fully reproducible computational, linguistic, cryptographic, and epigraphic investigation of the **Rongorongo** script of Rapa Nui (Easter Island), built with strict anti-hallucination controls: frozen tablet-level blind holdout validation, calibrated positive/negative Polynesian controls (`0%` false positives), pure sequential information transfer (`SeqGain = lp2 − lp1`), forward-over-reverse (`fwd > rev`) tests, and multi-restart convergence gates.

> **Full technical monograph:** **[`REPORT.md`](REPORT.md)**  
> **Master Research Hub:** **[`ancient-scripts-decipherment-lab`](https://github.com/KubaFracek/ancient-scripts-decipherment-lab)**  
> **Companion decipherment labs:** [`khitan-small-script-decipherment-lab`](https://github.com/KubaFracek/khitan-small-script-decipherment-lab) · [`byblos-decipherment-lab`](https://github.com/KubaFracek/byblos-decipherment-lab) · [`linear-a-decipherment-lab`](https://github.com/KubaFracek/linear-a-decipherment-lab)

---

## What Does Rongorongo Look Like? (Visual Primer for General Readers)

Because **Rongorongo** (Easter Island / Rapa Nui, ~1200–1860 CE) is not yet in Unicode, technical papers usually show strings of 3-digit Barthel catalog numbers like `040-040-390.041-378` or `090.076-600-002`. Every glyph below is rendered using ClueSurf's open **MarkRongoRongo** typeface (`assets/fonts/MarkRongoRongo-Regular.otf`, SIL OFL 1.1) built from Thomas Barthel's (1958) authentic drawings so anyone can immediately see what is carved onto the wooden tablets:

- **Pictorial glyphs fused into compound ligatures:** Over **600 shapes** depicting humans (`200`), frigate birds (`600`), fish (`700`), turtles (`280`), crescent moons (`040/041`), hands (`006`), and staffs (`001`). **45.3% of all glyphs are fused into compound ligatures** (written with dots, e.g., `001.006` or `090.076`), which agree **91.8%** across parallel tablets (`κ = 0.798`).
- **Reverse boustrophedon:** Scribes carved lines upside-down relative to each other — at the end of every line you literally rotate the wooden tablet 180° to keep reading!
- **Real confirmed structures visible immediately:** Below you can see the verbatim **Mamari (`C`) Lunar Calendar** (`Ca7`, 6 moon crescents in a row, `p = 3.60 × 10⁻²⁰`), the **Santiago Staff (`I`) `X¹ Y Z` triads** (`Ia2`, marked every 3rd token by red `076`, `z = +25.85`), an **8-token verbatim parallel line** copied across two different museums' tablets (`Great Santiago H` vs. `Great St. Petersburg P`), and **6 empirical scribal allograph pairs** discovered automatically (`002 ↔ 021`, `400 ↔ 600`, `050 ↔ 132`, etc.).

### Plate 1 — How Rongorongo Works & Real Carved Passages (Mamari Calendar, Santiago Staff Triads & Parallel Tablets `H` vs. `P`)
![How Rongorongo Looks & Works — Visual Primer](assets/rongorongo_script_primer_plates.png)

### Plate 2 — Visual Glyph Atlas of Core Signs, Empirical Allograph Pairs & Anchors (`exp01`–`exp06`)
![Visual Glyph Atlas of Rongorongo Core Signs, Allographs & Anchors](assets/rongorongo_glyph_atlas_discoveries.png)

---

## Core Findings at a Glance

- **Complete Unified Corpus (`exp00`):** 26 tablets (`A–Z`), 314 lines, **10,716 intact tokens**, **14,325 decomposed Barthel glyphs** (`45.3%` inside ligatures), paired with **95 pre-1941 authentic Old Rapa Nui chapters** (**37,493 native words**, **68,186 `(C)V` open syllables**, `V = 49–54`) and the **1,783-headword CEIPP Rapa Nui Dictionary**. Blind holdout (`C, I, N, O, V, X, Y`, `26.0%`) frozen with **`0.14%`** cross-split 5-gram overlap.
- **Ligatures Are Strongly Linguistic (`exp01`, `exp02`):** Shuffle-corrected excess bigram MI *inside* ligatures (`0.925 bits`) is **`2.47×` higher** than across glyph boundaries (`0.375 bits`), and ligature attachment agrees **`91.80%`** (**Cohen's `κ = 0.7976`**) across `2,061` aligned glyphs in 55 cross-tablet parallel passages.
- **Logosyllabic Typology & Structural Anchors Verified (`exp01`–`exp03`):**
  - Heaps' `β = 0.47–0.53` and tablet concentration `HHI z = 5.17–5.96` place Rongorongo in a **mixed logosyllabic / morphographic-syllabic regime** rather than pure 50-sign CV (`β = 0.09–0.15`) or low-productivity mnemonics (`β = 0.19`).
  - **Mamari (`C`) lunar calendar (`Ca6–Ca9`)** verified at **`p = 3.60 × 10⁻²⁰`** (`36.83×` global crescent enrichment).
  - **Santiago Staff (`I`) `X¹ Y Z` triads** verified at **`z = +25.85`** (`56.2%` exact step-3 intervals; strongly distinct slot vocabularies `JS(X,Y) z = +13.6`), while linear genealogical chaining (`Z_n = X_{n+1}`) is falsified (`2.5%`).
  - **Empirical parallel allographs** (`326` flanked substitutions) confirm `400 ↔ 600` (`n=11`) while uncovering `91.7%` additional scribal pairs (`002 ↔ 021`, `050 ↔ 132`, `093 ↔ 095`, `056 ↔ 084`, `254 ↔ 256`, `045 ↔ 046`).
- **Blind Audit of Published Proposals (`exp03`):** Calibrated at **100% TP / 0% FP** on 10-sign Old Rapa Nui CV keys (`z_SG = +5.08–+5.89`), **0/7** published phonetic tables (Davletshin 2022, Metoro/Jaussen, Fischer 1997, Pozdniakov rank-CV) achieve statistically significant cross-glyph `SeqGain` on Exploration or Blind Holdout.
- **Falsification of Pure CV & Exact Detectability Frontier (`exp04`–`exp06`):**
  - Our calibrated SA + 2-opt solver recovers **`100.0%` (20/20)** of top-20 Old Rapa Nui CV syllables on pure CV, `25%–40%` logosyllabary, and article-dropped chant controls (`0%` false positives), yet **every unsplit Rongorongo representation fails all blind-holdout gates**.
  - **Information-Theoretic Frontier:** Unsupervised CV recovery collapses sharply between **`25%` and `50%` logograms**, and even `10–20` verified phonetic anchors fail completely (`0%`) unless logograms are separated from syllabograms first (**Two-Condition Theorem**).

---

## Visual Summary

| Typology & Ligature Binding (`exp01`) | Parallels, Triads & Reduplication (`exp02`) |
|---|---|
| ![Typology](experiments/exp01_script_typology/script_typology_phase_space.png) | ![Structure](experiments/exp02_structural_analysis/structural_analysis_overview.png) |

| Blind Audit of Prior Keys (`exp03`) | Calibrated CV Solver (`exp04`) |
|---|---|
| ![Anchors](experiments/exp03_anchors_and_priors/anchors_and_priors_audit.png) | ![CV Solver](experiments/exp04_cv_grid_solver/cv_solver_calibration_and_results.png) |

| Hybrid Logosyllabic Frontier (`exp05`) | Artifact Check & Two-Condition Theorem (`exp06`) |
|---|---|
| ![Hybrid](experiments/exp05_hybrid_logosyllabic_solver/hybrid_logosyllabic_and_boundary.png) | ![Frontier](experiments/exp06_boundary_and_anchors/information_theoretic_frontier.png) |

---

## Reproducing All Experiments

All experiments run deterministically (`seed=42`) from `D:\Dev\BYBLOS\Rongorongo`:

```powershell
python experiments/exp00_corpus_audit/run.py
python experiments/exp01_script_typology/run.py
python experiments/exp02_structural_analysis/run.py
python experiments/exp03_anchors_and_priors/run.py
python experiments/exp04_cv_grid_solver/run.py
python experiments/exp05_hybrid_logosyllabic_solver/run.py
python experiments/exp06_boundary_and_anchors/run.py
python src/render_visual_guides.py
```

## Directory Layout

- `assets/` — Authentic Barthel (1958) SIL OFL font (`MarkRongoRongo-Regular.otf` + `mapping.json`) and rendered layperson visual primer & discovery glyph atlas PNGs (`rongorongo_script_primer_plates.png`, `rongorongo_glyph_atlas_discoveries.png`).
- `src/rongorongo_corpus.py` — Lossless CEIPP XML + `rongorongo.top` JSON parser (`intact`, `decomposed`, `reduced_core`, `reduced_p52`).
- `src/polynesian_corpora.py` — Pre-1941 Old Rapa Nui corpus & CEIPP dictionary loader, exact `(C)V` syllabifier, comparanda loaders, and calibrated synthetic control generators.
- `src/render_visual_guides.py` — Deterministic renderer for the authentic Barthel Rongorongo visual primer and glyph atlas plates.
- `data/external/` — Raw downloaded primary Rongorongo, Old Rapa Nui, and Polynesian corpora.
- `data/processed/` — Frozen blind split (`splits.json`), unified corpus (`rongorongo_unified.json`), and empirical parallel allographs (`empirical_allographs.json`).
- `experiments/exp00_*` – `exp06_*` — Self-contained experiments, each with `run.py`, `config.json`, `metrics.json`, `notes.md`, and PNG plots.
