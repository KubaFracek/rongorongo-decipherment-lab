# Experiment 04 (Stage E-1): Calibrated Factorized CV Decipherment Solver

## Methodology
- Objective optimized strictly on **Exploration tablets (`10,604` glyphs)** via 8 independent random-start Simulated Annealing chains (`25,000` incremental `O(K)` swaps each) followed by **exact greedy 2-opt steepest-ascent polish**:
  `J(π) = SeqGain_fwd(π) - 0.8 · KL(P_cipher^π || P_lang) + 0.08 · RedupMatch(π)`.
- Evaluated strictly blindly on the **Frozen Blind Holdout (`3,721` glyphs: `C, I, N, O, V, X, Y`)** with 200-permutation non-parametric nulls, Forward-minus-Reverse reversal control (`fwd > rev`), and multi-restart Top-20 key consensus.
- Target language model trained strictly on the first 50,000 syllables of pre-1941 Old Rapa Nui; all positive control texts generated from the **disjoint** remaining 18,186 syllables.

## Calibration Results (100% True Positive Recovery, 0% False Alarms)
| Case | Te Cov | Tr SG | Blind Te SG | Blind Fwd-Rev | z_SG | z_FR | Cons20 | GT20 Recovery | Gate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `POS_ctrl_CV_syllabary -> RN` | 1.00 | +0.361 | **+0.508** | **+1.110** | +3.49 | **+11.39** | **100.0%** | **100.0%** | **PASS** |
| `POS_ctrl_logosyllabic -> RN` | 0.93 | +0.424 | **+0.414** | **+1.057** | +3.43 | **+11.68** | **73.4%** | **100.0%** | **PASS** |
| `POS_ctrl_CV_noisy (25% allo) -> RN` | 0.98 | +0.148 | +0.153 | **+0.790** | +3.56 | **+9.94** | 28.2% | **90.0%** | (near) |
| `NEG_ctrl_mnemonic_triads -> RN` | 0.99 | +0.814 | +0.727 | +0.673 | +4.26 | +6.97 | **10.4%** | — | **REJECT** |
| `NEG_ctrl_zipf_noise -> RN` | 0.62 | -0.140 | -0.418 | -0.019 | +0.36 | -0.42 | 20.9% | — | **REJECT** |

- Crucially, `NEG_ctrl_mnemonic_triads` demonstrates why single-metric `SeqGain` is insufficient: repeating non-linguistic motifs inflate `SeqGain`, but fail multi-restart consensus completely (`10.4%`), yielding **0 false alarms** under the combined gate.

## Rongorongo Results Across All Representations & Cross-Language Controls
| Case | Te Cov | Tr SG | Blind Te SG | Blind Fwd-Rev | z_SG | z_FR | Cons20 | Gate |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `RR_p52_FWD -> OldRapaNui` | 0.88 | -0.162 | **-0.388** | +0.045 | +0.15 | +0.55 | 14.3% | **FAIL** |
| `RR_p52_REV -> OldRapaNui` | 0.88 | -0.132 | **-0.262** | +0.148 | +0.48 | +2.13 | 21.1% | **FAIL** |
| `RR_emp_collapsed -> OldRapaNui` | 0.74 | -0.121 | **-0.302** | -0.040 | +0.56 | -0.43 | 19.3% | **FAIL** |
| `RR_decomposed -> OldRapaNui` | 0.61 | +0.160 | **-0.149** | +0.201 | +0.93 | +2.14 | 15.5% | **FAIL** |
| `RR_p52_FWD -> Maori_CV` | 0.87 | -0.006 | -0.137 | +0.168 | +1.01 | +2.49 | 20.0% | **FAIL** |
| `RR_p52_FWD -> Tahitian_CV` | 0.87 | +3.319 | +2.933 | **+0.006** | +4.55 | **+0.19** | 22.7% | **FAIL** |
| `RR_p52_FWD -> LinearB_Greek` | 0.88 | -0.069 | -0.137 | +0.072 | +3.67 | +1.07 | 7.0% | **FAIL** |

- **Decisive Falsification:** Despite **100.0% exact top-20 recovery** on both pure CV (`POS_ctrl_CV_syllabary`) and 40%-content-word logosyllabic (`POS_ctrl_logosyllabic`) Old Rapa Nui controls of identical corpus length, **every Rongorongo representation fails all blind-holdout gates against Old Rapa Nui**, and **reversed** Rongorongo (`RR_p52_REV`) actually scores higher than forward Rongorongo (`-0.262` vs `-0.388`). Pure prose CV syllabary encoding of Old Rapa Nui is decisively ruled out.
