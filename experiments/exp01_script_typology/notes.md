# Experiment 01 (Stage B): Script Typology & Calibrated Benchmark

## Hypotheses Tested
1. **H1 (Full Writing vs Non-Linguistic Mnemonics / Proto-Writing — Sproat 2014/2023):** Tested across all 4 Rongorongo representations (`intact`, `decomposed`, `reduced_core`, `reduced_p52`) against 5 length-matched calibrated synthetic controls (`ctrl_cv_syllabary`, `ctrl_cv_noisy`, `ctrl_logosyllabic`, `ctrl_mnemonic_triads`, `ctrl_zipf_noise`) and real-world Polynesian (`Rapa Nui CV/Words`, `Māori CV`, `Tahitian CV`) & non-Polynesian (`Linear B`, `Linear Elamite`, `Middle Egyptian`) scripts.
2. **H2 (Pure ~55-sign CV Syllabary vs Mixed Logosyllabic System):** Tested via Heaps' productivity exponent `β`, shuffle-corrected excess mutual information `ΔMI`, tablet-concentration permutation `z`-scores (`HHI z`), per-sign directional entropy asymmetry (`H_L - H_R`), and a direct information-theoretic test of ligature boundaries.

## Key Quantitative Findings

| Corpus | N | V | H1 | ΔMI (bits) | Heaps β | AA/null | ABAB rate | Rep3 cov | \|ΔH_LR\| | HHI z |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `RR_intact` | 10,716 | 2,116 | 9.02 | 0.359 | 0.754 | **5.89** | 0.0092 | 0.125 | 0.232 | 5.76 |
| `RR_decomposed` | 14,325 | 631 | 7.24 | 0.495 | 0.532 | 2.35 | **0.0152** | 0.265 | 0.443 | **5.96** |
| `RR_reduced_core` | 14,325 | 427 | 6.88 | 0.461 | 0.471 | 2.16 | **0.0160** | 0.296 | 0.416 | **5.17** |
| `RR_reduced_p52` | 15,958 | 250 | 5.59 | 0.369 | 0.427 | 1.08 | **0.0180** | 0.544 | 0.506 | 5.77 |
| `ctrl_cv_syllabary` | 14,325 | 48 | 4.87 | 0.645 | 0.092 | 0.62 | **0.0181** | 0.779 | 0.500 | 3.62 |
| `ctrl_logosyllabic` | 14,325 | 101 | 5.23 | 0.830 | 0.284 | 0.83 | 0.0119 | 0.720 | 0.859 | 3.62 |
| `ctrl_mnemonic_triads` | 14,325 | 55 | 4.96 | 1.178 | 0.193 | 0.73 | 0.0005 | 0.792 | 0.517 | 0.94 |
| `ctrl_zipf_noise` | 14,325 | 631 | 7.24 | 0.007 | 0.499 | 0.97 | 0.0001 | 0.034 | 0.168 | -0.11 |
| `real_RapaNui_CV_chapters` | 10,619 | 47 | 4.83 | 0.689 | 0.147 | 0.78 | **0.0121** | 0.765 | 0.557 | 4.25 |
| `real_RapaNui_WORDS_chapters` | 6,048 | 682 | 6.79 | 0.715 | 0.705 | 0.14 | 0.0007 | 0.366 | 1.329 | 7.21 |
| `real_LinearB_syl` | 8,751 | 89 | 5.73 | 0.430 | 0.227 | 0.45 | 0.0110 | 0.246 | 0.346 | 3.85 |

1. **Ligatures Are Strongly Linguistic/Morphemic (`2.47×` Higher Excess MI Inside Ligatures):**
   - Transitions strictly inside Barthel ligatures have shuffle-corrected `ΔMI = 0.9249 bits` (`N = 3,637`), versus only `0.3746 bits` (`N = 10,392`) across inter-glyph boundaries (`-`) — a **`2.47×`** ratio (`2.44×` in `reduced_core`). Ligature grouping is unmistakably non-random and reflects tight internal sign binding (words/morphemes or logogram+complement compounds), corroborating the Aug 2026 Zenodo parallel-tablet ligature stability result.
2. **Neither Pure Zipf Noise Nor Low-Productivity Mnemonics, Nor a Clean 50-Sign Pure CV Syllabary:**
   - Rongorongo exhibits substantial sequential information (`ΔMI = 0.46–0.50 bits`, vs `0.007` for Zipf noise and `0.430` for Linear B).
   - However, its Heaps' exponent (`β = 0.47–0.53`) and mean tablet-concentration `HHI z = 5.17–5.96` sit **markedly above** pure Old Rapa Nui CV (`β = 0.09–0.15`, `HHI z = 3.62–4.25`) and noisy CV (`HHI z = 2.90`), pointing strongly toward either a **mixed logosyllabic system** (core phonetic syllabary + topic-specific logograms/determinatives) or heavy unresolved graphic allography.
   - Specifically, figurative/special signs (`076` `z=+166.0`, `090` `z=+50.3`, `741` `z=+28.3`, `070` fish `z=+27.5`, `025` `z=+25.0`, `710` `z=+16.9`, `760` `z=+13.1`) show extreme tablet-specificity consistent with logograms, delimiters, or topical markers.
3. **Strong Directional Asymmetry (`H_L - H_R`):**
   - Sign `064` (`H_L - H_R = -3.08 bits`, `AA = 0.0`) acts like a sharp post-base/pre-open grammatical boundary marker (parallel to Old Rapa Nui `na`, `te`, `ka`), while `073` (`+2.14`), `280` (`+1.80`), `015` (`+1.73`), and `090` (`+1.64`) strongly constrain their right neighbor (candidate compound-initial signs or determinatives).
4. **Dual Repetition Signal (`AA` vs `ABAB`):**
   - Disyllabic `ABAB` repetition (`1.52%–1.80%`) matches authentic Old Rapa Nui CV (`1.21%–1.81%`) and exceeds non-linguistic mnemonics (`0.05%`) and word-level text (`0.07%`) by 20–30×.
   - Yet immediate `AA` repetition (`2.16×–5.89×` above chance) is *dramatically higher* than natural Polynesian CV (`0.45×–0.79×`), indicating non-prose enumerative/ritual/iconic repetition mixed into the corpus — to be dissected per-tablet and per-motif in Stage C (`exp02`) and Stage D (`exp03`).
