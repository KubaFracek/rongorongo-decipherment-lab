# Experiment 05 (Stage E-2): Hybrid Logosyllabic, Article-Dropped Chant, Ligature-Internal & Detectability Frontier

## Hypotheses Tested
1. **E1 (Article-Dropped / Telegraphic Chant Old Rapa Nui):** Removing standalone `te, he` (`RN_Chant`) or all functional particles (`RN_Lex`).
   - Positive control `POS_Chant_NoTeHe -> RN_Chant` still achieves **100.0% exact Top-20 recovery** (`Fwd-Rev = +0.641, z_FR = +6.77, Cons20 = 46.0%`), and `POS_PureLex_NoPart -> RN_Lex` achieves **60.0% recovery** (`z_FR = +5.49`).
   - On Rongorongo, `RR_emp -> RN_Chant` fails completely (`TeSG = -0.344, TeF-R = -0.062, Cons20 = 16.3%`). Interestingly, `RR_p52_ProseOnly -> RN_Chant` (excluding Tablet `I` and Mamari calendar `Ca6–Ca9`) reaches `z_FR = +3.12, Cons20 = 27.0%` (still negative `TeSG = -0.086`, FAIL) — requiring a dedicated artifact check in `exp06` because `reduced_p52` splits `2XX -> [200, tail]` unidirectionally!
2. **E2 (Masked-Logogram Hybrid & Ligature-Internal Word-Spell Solver):**
   - Masking high-HHI (`z ≥ 4.5`) and `700`-series logogram candidates (`RR_MaskedLogo_Emp`) still fails (`TeSG = -0.075` to `-0.344`, `Cons20 = 9.0%–17.0%`).
   - Strictly within-ligature pairs (`RR_LigatureInternal -> RN_WordInt`) yield positive raw `TeSG = +0.622, TeF-R = +1.103`, but fail significance (`z_SG = +1.69, z_FR = +1.66`) and convergence (`Cons20 = 14.0%`).
3. **E3 (Solver-Free Spectral & Transition Asymmetry Geometry):**
   - Rongorongo's transition matrix (`RR_decomposed`: `Asymmetry = 0.890, SVD_EffRank = 0.430`; `RR_emp`: `0.741, 0.439`) sits closer to Old Rapa Nui CV/Chant (`0.813–0.953, 0.465–0.471`) than to pure word-level logography (`1.357, 0.290`), ruling out pure word-level logography while pointing to either heavy mixed logosyllabism or heavy unresolved allography/ligature fusion.
4. **E4 (Exact Information-Theoretic Phase Transition — 0% to 92% Logogram Sweep):**
   - Unsupervised CV recovery maintains **100.0% Top-20 accuracy** at **`0%` and `25%` word-level logograms** (`Cons20 = 44–64%, z_FR = +7.0 to +9.3`), then undergoes a **sharp phase transition between `25%` and `50%` logograms**, collapsing to `20.0%` at `50%`, `15.0%` at `65%`, and `0%–10%` at `75%–92%` (`Cons20 = 8.7%–25.7%`).
   - This establishes an exact quantitative lower bound: if Rongorongo encodes Old Rapa Nui, **>40–50% of its running text must be non-CV** (logograms, unsplit compound signs, determinatives, or unresolved graphic variants), placing pure unsupervised cryptographic decipherment strictly beyond the information-theoretic frontier without verified external phonetic anchors.
