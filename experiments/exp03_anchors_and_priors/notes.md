# Experiment 03 (Stage D): Verification of External Anchors & Prior Phonetic Proposals

## 1. External Anchor #1 — Mamari Lunar Calendar (`Ca6–Ca9`, Holdout Tablet `C`)
- **Confirmed at `p = 3.60 × 10^{-20}`:** Across `Ca6–Ca9` (`154` decomposed glyphs), crescent signs `041/042` occur `17` times in `17` distinct clusters (`18.21×` enrichment vs the rest of Mamari `p = 1.30 × 10^{-10}`; `36.83×` enrichment vs the other 25 tablets `p = 3.60 × 10^{-20}`). Including Barthel's right-facing crescent `040`, crescents `040–042` peak at **45% of all glyphs on `Ca7`** and **42% on `Ca8`**, independently verifying the Barthel (1958) / Guy (1990) synodic lunar calendar zone on Blind Holdout Tablet `C`.
- **Crescent Multiplication (Davletshin 2012b):** Across all 26 tablets, `041/042` appears as `58` singletons and `2` pairs (additional multiplied sequences use `040` or ligatures with `040/041`).

## 2. External Anchor #2 — Polynesian Reduplication Topology (`ABAB` & `AAA`)
- While Rongorongo's overall `ABAB` rate (`1.60%`) closely matches authentic Old Rapa Nui CV (`1.32%`), its **internal frequency topology diverges sharply from prose CV with obligatory articles**:
  - In **Old Rapa Nui CV**, the top-5 highest-frequency syllables (`a, i, te, he, o`) are **suppressed** in `ABAB` (`obs/exp = 0.86`) because functional particles rarely enter lexical reduplication.
  - In **Rongorongo**, the top-5 signs are **enriched** in `ABAB` on BOTH Exploration (`obs/exp = 1.39`) and Blind Holdout (`obs/exp = 1.31`), with higher `ABAB/BABA` reverse overlap (`61%–71%` vs `49%` in Old Rapa Nui CV).
  - This provides independent quantitative corroboration of Davletshin's (2022) observation that the ubiquitous Polynesian article `te` is either omitted (chant/telegraphic style) or fused into logograms rather than standing as a standalone ~8% particle sign.

## 3. External Anchor #3 — Calibrated Blind-Holdout & Reversal Audit of Published Proposals
- **Strict Anti-Hallucination Evaluator:** Cross-glyph `SeqGain = mean(PMI(last_syl(g_i), first_syl(g_{i+1})))` trained on 68,186 authentic Old Rapa Nui CV syllables, scored strictly across distinct adjacent mapped glyphs (zero logogram-internal inflation), evaluated against 500 random permutations of the exact same phonetic values across the exact same glyphs, plus Forward-minus-Reverse (`fwd > rev`) gate (`SeqGain > 0`, `fwd > rev`, `z_SG ≥ +2.5`, `z_F-R ≥ +2.0`).
- **Perfect Calibration (`100%` TP, `0%` FP):**
  - `POS_ctrl_CV_true_10signs` (Train): `SeqGain = +0.2270`, `Fwd-Rev = +0.7962`, **`z_SG = +5.08`, `z_F-R = +3.99` → PASS**.
  - `POS_ctrl_CV_true_10signs` (Holdout): `SeqGain = +0.2895`, `Fwd-Rev = +0.9387`, **`z_SG = +5.89`, `z_F-R = +4.64` → PASS**.
  - All 3 negative controls (`NEG_ctrl_CV_false_10signs`, `NEG_ctrl_mnemonic_10signs`, `NEG_ctrl_zipf_10signs`) → **REJECTED (`0` false positives)**.
- **Result on ALL 7 Published / Seed Rongorongo Proposals:** **0/7 pass** on either Exploration or Blind Holdout (`Davletshin2022_Syllabic`, `Davletshin2022_Logosyllabic`, `Metoro_Jaussen_IconicWords`, `Metoro_Jaussen_AcrophonicCV`, `Fischer1997_TriadicLexical`, `Pozdniakov_Rank15_CV`, `StageC_StructuralParticleSeed`), all producing negative `SeqGain` (`-0.30` to `-1.05 bits`) and non-significant permutation `z`-scores (`-1.09` to `+1.49`). No previously published phonetic table exhibits statistically significant cross-glyph Old Rapa Nui sequential transfer.
