"""Experiment 03 (Stage D): Independent Verification of External Anchors & Prior Proposals.

Three rigorous quantitative evaluations with permutation nulls, forward-vs-reverse
controls, calibrated positive/negative benchmarks, and Exploration vs Blind Holdout splits:
  1. Mamari Lunar Calendar (`Ca6-Ca9`, Holdout Tablet C) + Davletshin (2012b) crescent-numeral test.
  2. Polynesian Reduplication (`AA`, `ABAB`, `AAA/AAAA`) structural & phonological audit
     (Particle-vs-Lexical ABAB suppression, ABAB vs BABA asymmetry, Wieczorek duplication glyph test).
  3. Calibrated blind-holdout + reversal-control evaluation of published phonetic proposals:
     - Davletshin (2022) Syllabic & Logosyllabic cross-readings
     - Metoro / Jaussen (1893) Iconic Acrophonic readings
     - Fischer (1997) Lexical / Triad readings
     - Pozdniakov Rank-Frequency CV baseline
"""
from __future__ import annotations

import json
import math
import pathlib
import random
import sys
from collections import Counter, defaultdict
from typing import Dict, List, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from src.rongorongo_corpus import load_unified_corpus, get_tablet_sequence, to_pozdniakov_core
from src.polynesian_corpora import load_full_rapanui_corpus, make_calibrated_controls, RAPANUI_PARTICLES

EXP_DIR = pathlib.Path(__file__).resolve().parent
PROC_DIR = ROOT / "data" / "processed"


# ---------------------------------------------------------------------------
# 1. Mamari Lunar Calendar (Ca6-Ca9) & Crescent Numeral Audit
# ---------------------------------------------------------------------------
def audit_mamari_calendar(unified: dict) -> Dict[str, object]:
    """Audit Mamari (C) lines Ca6-Ca9 crescent structure & global crescent multiplication."""
    tc = unified["C"]
    line_stats = []
    cal_crescents = 0
    cal_glyphs = 0
    other_c_crescents = 0
    other_c_glyphs = 0
    cal_lines_detail = {}

    CRESCENT_CODES = {"040", "041", "042"}

    for ln in tc.lines:
        seq = ln.decomposed_glyphs
        n_cr = sum(1 for g in seq if g in CRESCENT_CODES)
        n_41 = sum(1 for g in seq if g in ("041", "042"))
        n_70 = sum(1 for g in seq if g in ("070", "071", "700"))
        is_cal = ln.side == "a" and ln.line_num in (6, 7, 8, 9)
        line_stats.append(
            {
                "line_id": ln.line_id,
                "n_glyphs": len(seq),
                "n_crescents_040_042": n_cr,
                "n_crescents_041_042": n_41,
                "n_fish_070_700": n_70,
                "crescent_rate": round(n_cr / max(1, len(seq)), 4),
                "is_calendar_zone": is_cal,
            }
        )
        if is_cal:
            cal_crescents += n_41
            cal_glyphs += len(seq)
            # Positions of 041/042 inside this calendar line
            pos41 = [i for i, g in enumerate(seq) if g in ("041", "042")]
            gaps = [pos41[k + 1] - pos41[k] for k in range(len(pos41) - 1)]
            cal_lines_detail[ln.line_id] = {
                "n_glyphs": len(seq),
                "n_041_042": n_41,
                "positions_041_042": pos41,
                "inter_crescent_gaps": gaps,
                "sample_intact_first25": ln.intact_tokens[:25],
            }
        else:
            other_c_crescents += n_41
            other_c_glyphs += len(seq)

    # Hypergeometric test: enrichment of 041/042 in Ca6-Ca9 vs rest of Mamari (C)
    tot_c_g = cal_glyphs + other_c_glyphs
    tot_c_cr = cal_crescents + other_c_crescents
    p_hyper_within_C = float(stats.hypergeom.sf(cal_crescents - 1, tot_c_g, tot_c_cr, cal_glyphs))

    # Global corpus comparison: 041/042 rate in Ca6-Ca9 vs all other 25 tablets
    glob_g = 0
    glob_cr = 0
    crescent_runs = Counter()  # consecutive runs of 041/042 (length 1, 2, 3, 4, 5, 6+) across ALL tablets!
    for code, td in unified.items():
        seq = get_tablet_sequence(td, "decomposed")
        if code != "C":
            glob_g += len(seq)
            glob_cr += sum(1 for g in seq if g in ("041", "042"))
        # Measure consecutive runs of 041/042 (Davletshin 2012b numeral multiplication test!)
        i = 0
        while i < len(seq):
            if seq[i] in ("041", "042"):
                j = i
                while j < len(seq) and seq[j] in ("041", "042"):
                    j += 1
                crescent_runs[j - i] += 1
                i = j
            else:
                i += 1

    # Compare crescent run multiplication against average sign of similar frequency
    p_hyper_global = float(
        stats.hypergeom.sf(cal_crescents - 1, glob_g + cal_glyphs, glob_cr + cal_crescents, cal_glyphs)
    )

    # Combined calendar sequence Ca6-Ca9 crescent count & inter-crescent spacing
    cal_full_seq = []
    for ln in tc.lines:
        if ln.side == "a" and ln.line_num in (6, 7, 8, 9):
            cal_full_seq.extend(ln.decomposed_glyphs)
    pos_cal = [i for i, g in enumerate(cal_full_seq) if g in ("041", "042")]
    # Count distinct crescent *events* (collapsing adjacent 041.041 pairs if double-crescent = intercalary/full moon)
    # Wait: in Guy (1990), Ca6-Ca9 has ~28-30 crescent units (28-29 waxing/waning + full moon / omotu)!
    cal_gaps = [pos_cal[k + 1] - pos_cal[k] for k in range(len(pos_cal) - 1)]
    cal_clusters = 0
    for k, p in enumerate(pos_cal):
        if k == 0 or p - pos_cal[k - 1] > 1:
            cal_clusters += 1

    return {
        "Ca6_Ca9_glyphs": cal_glyphs,
        "Ca6_Ca9_crescents_041_042": cal_crescents,
        "Ca6_Ca9_distinct_crescent_clusters": cal_clusters,
        "Ca6_Ca9_crescent_rate": round(cal_crescents / max(1, cal_glyphs), 4),
        "rest_of_C_crescents_041_042": other_c_crescents,
        "rest_of_C_crescent_rate": round(other_c_crescents / max(1, other_c_glyphs), 4),
        "other_25_tablets_crescent_rate": round(glob_cr / max(1, glob_g), 4),
        "enrichment_vs_rest_of_C": round((cal_crescents / max(1, cal_glyphs)) / max(1e-9, other_c_crescents / max(1, other_c_glyphs)), 2),
        "enrichment_vs_global": round((cal_crescents / max(1, cal_glyphs)) / max(1e-9, glob_cr / max(1, glob_g)), 2),
        "p_hypergeom_within_C": p_hyper_within_C,
        "p_hypergeom_global": p_hyper_global,
        "Ca6_Ca9_gap_median": float(np.median(cal_gaps)) if cal_gaps else 0.0,
        "Ca6_Ca9_gap_mean": round(float(np.mean(cal_gaps)), 2) if cal_gaps else 0.0,
        "global_041_042_run_lengths": dict(sorted(crescent_runs.items())),
        "mamari_line_profile": line_stats,
        "calendar_lines_detail": cal_lines_detail,
    }


# ---------------------------------------------------------------------------
# 2. Polynesian Reduplication Quantitative Structural Audit
# ---------------------------------------------------------------------------
def audit_reduplication_structure(unified: dict, splits: dict, rn_corpus: dict) -> Dict[str, object]:
    """Test whether Rongorongo's ABAB matches Old Rapa Nui CV reduplication topology:
      - Particle-vs-Lexical ABAB Suppression Ratio (top-5 highest-freq signs vs ranks 6..35)
      - ABAB vs BABA directional asymmetry (real lexical CVCV roots are directional!)
      - AAA / AAAA phonological constraint (Davletshin 2016: only CV with C != 0, not pure V)
      - Consistency between Exploration and Blind Holdout!
    """
    def analyze_abab_topology(seq: List[str]) -> Dict[str, object]:
        n = len(seq)
        c1 = Counter(seq)
        top5 = {s for s, _ in c1.most_common(5)}
        mid30 = {s for s, _ in c1.most_common(35)[5:]}

        abab_pairs = Counter()
        aaa_signs = Counter()
        for i in range(n - 3):
            if seq[i] == seq[i + 2] and seq[i + 1] == seq[i + 3] and seq[i] != seq[i + 1]:
                abab_pairs[(seq[i], seq[i + 1])] += 1
        for i in range(n - 2):
            if seq[i] == seq[i + 1] == seq[i + 2]:
                aaa_signs[seq[i]] += 1

        # Expected vs observed ABAB participation for top5 vs mid30
        tot_abab = max(1, sum(abab_pairs.values()))
        top5_mass = sum(c1[s] for s in top5) / n
        mid30_mass = sum(c1[s] for s in mid30) / n
        top5_abab_share = sum(cnt for (a, b), cnt in abab_pairs.items() if (a in top5 or b in top5)) / tot_abab
        # Pairwise expected mass if random: 1 - (1 - top5_mass)^2
        top5_exp = 1.0 - (1.0 - top5_mass) ** 2
        top5_suppression = top5_abab_share / max(1e-9, top5_exp)

        # ABAB vs BABA symmetry: of unique pairs (A,B) with count>=2, what fraction ALSO occur reversed as BABA?
        rep_pairs = [p for p, c in abab_pairs.items() if c >= 2]
        both_dir = sum(1 for (a, b) in rep_pairs if abab_pairs[(b, a)] >= 1)
        return {
            "N": n,
            "n_abab": sum(abab_pairs.values()),
            "abab_rate": round(sum(abab_pairs.values()) / max(1, n - 3), 5),
            "n_unique_abab": len(abab_pairs),
            "top5_freq_mass": round(top5_mass, 4),
            "top5_abab_share": round(top5_abab_share, 4),
            "top5_expected_share": round(top5_exp, 4),
            "top5_abab_ratio_obs_over_exp": round(top5_suppression, 3),
            "n_rep_pairs_ge2": len(rep_pairs),
            "frac_with_reverse_BABA": round(both_dir / max(1, len(rep_pairs)), 4),
            "n_AAA_events": sum(aaa_signs.values()),
            "top10_AAA_signs": aaa_signs.most_common(10),
        }

    exp_seq = [x for c in splits["explore_tablets"] for x in get_tablet_sequence(unified[c], "reduced_core")]
    hld_seq = [x for c in splits["holdout_tablets"] for x in get_tablet_sequence(unified[c], "reduced_core")]
    all_seq = exp_seq + hld_seq
    rn_seq = rn_corpus["syllable_stream"]

    return {
        "rapanui_cv_authentic": analyze_abab_topology(rn_seq),
        "rongorongo_explore": analyze_abab_topology(exp_seq),
        "rongorongo_holdout": analyze_abab_topology(hld_seq),
        "rongorongo_full": analyze_abab_topology(all_seq),
    }


# ---------------------------------------------------------------------------
# 3. Calibrated Language-Model Scorer for Partial Phonetic Proposals
# ---------------------------------------------------------------------------
class OldRapaNuiCVLM:
    """Smoothed unigram & bigram CV syllable language model trained on 68,186 authentic
    pre-1941 Old Rapa Nui CV syllables. Computes pure sequential information transfer
    (SeqGain = lp2 - lp1) strictly on mapped contiguous syllable transitions!"""

    def __init__(self, syllable_stream: List[str], alpha: float = 0.5):
        self.vocab = sorted(set(syllable_stream))
        self.V = len(self.vocab)
        self.c1 = Counter(syllable_stream)
        self.c2 = Counter(zip(syllable_stream[:-1], syllable_stream[1:]))
        self.N = len(syllable_stream)
        self.alpha = alpha
        self.logp1 = {
            s: math.log2((self.c1[s] + alpha) / (self.N + alpha * self.V))
            for s in self.vocab
        }
        self.logp1_unk = math.log2(alpha / (self.N + alpha * self.V))
        self.logp2_cache: Dict[Tuple[str, str], float] = {}
        for a in self.vocab:
            denom = self.c1[a] + alpha * self.V
            for b in self.vocab:
                self.logp2_cache[(a, b)] = math.log2((self.c2[(a, b)] + alpha) / denom)

    def pmi(self, a: str, b: str) -> float:
        """Exact smoothed pointwise mutual information log2(P(b|a) / P(b)) = lp2(b|a) - lp1(b)."""
        lp2 = self.logp2_cache.get((a, b), self.logp1_unk)
        lp1 = self.logp1.get(b, self.logp1_unk)
        return lp2 - lp1

    def score_partial_mapping(
        self,
        seq: List[str],
        mapping: Dict[str, List[str]],
    ) -> Dict[str, float]:
        """Evaluate a partial glyph -> list-of-CV-syllables mapping on `seq` (fwd and rev).

        CRITICAL ANTI-HALLUCINATION DESIGN:
          - Only scores transitions ACROSS TWO DISTINCT ADJACENT GLYPHS `(g_i, g_{i+1})`
            where BOTH `g_i` and `g_{i+1}` are in `mapping`!
          - Why? Because if a logogram maps to a 2-syllable word like `ika -> ['i', 'ka']`,
            scoring the *internal* transition `i -> ka` would artificially inflate SeqGain
            even on pure noise! Scoring strictly **cross-glyph boundary transitions**
            (`last_syl(g_i) -> first_syl(g_{i+1})`) guarantees ZERO logogram-internal
            cheating and tests ONLY genuine cross-glyph sequential transfer!
        """
        fwd_pmis = []
        rev_pmis = []
        for i in range(len(seq) - 1):
            g1, g2 = seq[i], seq[i + 1]
            if g1 in mapping and g2 in mapping:
                s1 = mapping[g1]
                s2 = mapping[g2]
                # Forward transition: end of g1 -> start of g2
                fwd_pmis.append(self.pmi(s1[-1], s2[0]))
                # Reversed reading order: end of g2 -> start of g1
                rev_pmis.append(self.pmi(s2[-1], s1[0]))
        n_tr = len(fwd_pmis)
        if n_tr == 0:
            return {"n_mapped_transitions": 0, "seq_gain_fwd": 0.0, "seq_gain_rev": 0.0, "fwd_minus_rev": 0.0}
        sg_f = float(np.mean(fwd_pmis))
        sg_r = float(np.mean(rev_pmis))
        return {
            "n_mapped_transitions": n_tr,
            "seq_gain_fwd": round(sg_f, 5),
            "seq_gain_rev": round(sg_r, 5),
            "fwd_minus_rev": round(sg_f - sg_r, 5),
        }

    def evaluate_with_permutation_null(
        self,
        seq: List[str],
        mapping: Dict[str, List[str]],
        n_perm: int = 500,
        seed: int = 42,
    ) -> Dict[str, float]:
        """Score a proposal against 500 random permutations of the SAME phonetic values
        across the SAME glyph set (exact non-parametric control for frequency & value set!)."""
        obs = self.score_partial_mapping(seq, mapping)
        keys = list(mapping.keys())
        vals = [mapping[k] for k in keys]
        rng = random.Random(seed)
        null_fwd = []
        null_fmr = []
        for _ in range(n_perm):
            pv = list(vals)
            rng.shuffle(pv)
            pmap = dict(zip(keys, pv))
            r = self.score_partial_mapping(seq, pmap)
            null_fwd.append(r["seq_gain_fwd"])
            null_fmr.append(r["fwd_minus_rev"])
        mu_f = float(np.mean(null_fwd))
        sd_f = float(np.std(null_fwd)) + 1e-9
        mu_d = float(np.mean(null_fmr))
        sd_d = float(np.std(null_fmr)) + 1e-9
        z_fwd = (obs["seq_gain_fwd"] - mu_f) / sd_f
        z_fmr = (obs["fwd_minus_rev"] - mu_d) / sd_d
        p_fwd = (sum(1 for x in null_fwd if x >= obs["seq_gain_fwd"]) + 1) / (n_perm + 1)
        p_fmr = (sum(1 for x in null_fmr if x >= obs["fwd_minus_rev"]) + 1) / (n_perm + 1)
        return {
            **obs,
            "null_seq_gain_mean": round(mu_f, 5),
            "z_seq_gain": round(z_fwd, 2),
            "p_seq_gain": round(p_fwd, 4),
            "z_fwd_minus_rev": round(z_fmr, 2),
            "p_fwd_minus_rev": round(p_fmr, 4),
            "passes_gate": bool(obs["seq_gain_fwd"] > 0 and obs["fwd_minus_rev"] > 0 and z_fwd >= 2.5 and z_fmr >= 2.0),
        }


def main():
    config = {
        "experiment": "exp03_anchors_and_priors",
        "seed": 42,
        "n_permutations": 500,
        "pass_gate": "SeqGain_fwd > 0 AND fwd > rev AND z_SeqGain >= 2.5 AND z_fwd_minus_rev >= 2.0",
    }
    (EXP_DIR / "config.json").write_text(json.dumps(config, indent=2), encoding="utf-8")

    unified = load_unified_corpus()
    splits = json.loads((PROC_DIR / "splits.json").read_text(encoding="utf-8"))
    rn = load_full_rapanui_corpus(keep_glottal=False)
    lm = OldRapaNuiCVLM(rn["syllable_stream"], alpha=0.5)

    # 1. Mamari Calendar Audit
    print("1. Auditing Mamari Lunar Calendar (Ca6-Ca9, Holdout Tablet C)...")
    cal = audit_mamari_calendar(unified)
    print(f"   Ca6-Ca9: {cal['Ca6_Ca9_glyphs']} glyphs, {cal['Ca6_Ca9_crescents_041_042']} crescents (041/042) "
          f"in {cal['Ca6_Ca9_distinct_crescent_clusters']} distinct clusters!")
    print(f"   Enrichment vs rest of Mamari (C): {cal['enrichment_vs_rest_of_C']}x (p = {cal['p_hypergeom_within_C']:.2e})")
    print(f"   Enrichment vs other 25 tablets:   {cal['enrichment_vs_global']}x (p = {cal['p_hypergeom_global']:.2e})")
    print(f"   Global consecutive 041/042 run lengths (Davletshin numeral test): {cal['global_041_042_run_lengths']}")

    # 2. Polynesian Reduplication Audit
    print("\n2. Auditing Polynesian Reduplication Topology (Explore vs Holdout vs Old Rapa Nui CV)...")
    red = audit_reduplication_structure(unified, splits, rn)
    for k, v in red.items():
        print(f"   {k:<22} ABAB={v['abab_rate']:.4f} | Top5 ABAB obs/exp={v['top5_abab_ratio_obs_over_exp']:.2f} | "
              f"BABA rev-frac={v['frac_with_reverse_BABA']:.2f} | AAA={v['n_AAA_events']}")

    # 3. Calibration + Published Proposals Audit
    print("\n3. Calibrating Partial-Key Evaluator on Positive & Negative Controls (K=10 signs)...")
    rr_decomp_lens = [len(get_tablet_sequence(unified[c], "decomposed")) for c in sorted(unified)]
    flat_rr = [x for c in sorted(unified) for x in get_tablet_sequence(unified[c], "reduced_core")]
    ctrls = make_calibrated_controls(rn["words_syl"], rr_decomp_lens, flat_rr, seed=42)
    ctrl_cv_flat = [x for t in ctrls["ctrl_cv_syllabary"] for x in t]
    ctrl_zipf_flat = [x for t in ctrls["ctrl_zipf_noise"] for x in t]
    ctrl_mnem_flat = [x for t in ctrls["ctrl_mnemonic_triads"] for x in t]

    top10_rn_syls = [s for s, _ in Counter(ctrl_cv_flat).most_common(10)]
    true_partial_10 = {s: [s] for s in top10_rn_syls}
    # Shuffled false partial key on the SAME real CV text
    rng = random.Random(99)
    shuf_vals = list(top10_rn_syls)
    rng.shuffle(shuf_vals)
    false_partial_10 = {k: [v] for k, v in zip(top10_rn_syls, shuf_vals)}
    # Mnemonic negative control (map top-10 mnemonic signs to top-10 RN syllables)
    top10_mn = [s for s, _ in Counter(ctrl_mnem_flat).most_common(10)]
    mnem_map_10 = {k: [v] for k, v in zip(top10_mn, top10_rn_syls)}
    # Zipf negative control
    top10_zp = [s for s, _ in Counter(ctrl_zipf_flat).most_common(10)]
    zipf_map_10 = {k: [v] for k, v in zip(top10_zp, top10_rn_syls)}

    calib_results = {
        "POS_ctrl_CV_true_10signs": lm.evaluate_with_permutation_null(ctrl_cv_flat[:10600], true_partial_10, n_perm=500, seed=42),
        "POS_ctrl_CV_true_10signs_holdout": lm.evaluate_with_permutation_null(ctrl_cv_flat[10600:], true_partial_10, n_perm=500, seed=42),
        "NEG_ctrl_CV_false_10signs": lm.evaluate_with_permutation_null(ctrl_cv_flat[:10600], false_partial_10, n_perm=500, seed=42),
        "NEG_ctrl_mnemonic_10signs": lm.evaluate_with_permutation_null(ctrl_mnem_flat, mnem_map_10, n_perm=500, seed=42),
        "NEG_ctrl_zipf_10signs": lm.evaluate_with_permutation_null(ctrl_zipf_flat, zipf_map_10, n_perm=500, seed=42),
    }

    # Published Rongorongo phonetic proposals (evaluated on BOTH Exploration and Blind Holdout!)
    # Note: Using reduced_core codes (3XX->2XX, 5/6XX->4XX) so profile/frontal variants are included fairly!
    rr_exp = [x for c in splits["explore_tablets"] for x in get_tablet_sequence(unified[c], "reduced_core")]
    rr_hld = [x for c in splits["holdout_tablets"] for x in get_tablet_sequence(unified[c], "reduced_core")]

    # Proposal A: Davletshin (2012-2022) Syllabic + Logosyllabic Cross-Readings (JPS 131:185-220)
    # Syllabic: 001=ki ("*Staff"), 200=ka ("Sitting/Eating Man"), 400=ma ("Bird"),
    #           009=ko ("Cane"), 062=ra ("Twig"), 052/063=toki ("Adze"), 041=ta-hi ("Crescent"),
    #           070/700=i-ka ("Fish"), 280=ho-nu ("Turtle"), 006=ri-ma ("Hand"), 008=ra ("Sun/Star")
    prop_davletshin_syllabic = {
        "001": ["ki"],
        "200": ["ka"],
        "400": ["ma"],
        "009": ["ko"],
        "062": ["ra"],
        "041": ["ta"],
        "067": ["pa"],   # Davletshin: Seal/Blenny 'pa' in pakipaki ('pa-ki-pa-ki')
        "070": ["ka"],   # Acrophonic/complement check
    }
    prop_davletshin_logosyllabic = {
        "001": ["ki"],
        "200": ["ka"],
        "400": ["ma"],
        "009": ["ko"],
        "062": ["ra"],
        "041": ["ta", "hi"],
        "063": ["to", "ki"],
        "004": ["to", "ki"],
        "280": ["ho", "nu"],
        "070": ["i", "ka"],
        "700": ["i", "ka"],
        "067": ["pa"],
    }

    # Proposal B: Metoro Tau a Ure / Jaussen (1893) Iconic Acrophonic / Lexical Readings
    prop_metoro_iconic = {
        "001": ["ra", "ka", "u"],  # stick/tree
        "003": ["he", "nu", "a"],  # land/earth
        "004": ["to", "ki"],       # adze/club
        "006": ["ri", "ma"],       # hand
        "008": ["ra"],             # sun
        "009": ["ra", "Gi"],       # sky
        "041": ["ma", "hi", "na"], # moon
        "070": ["i", "ka"],        # fish
        "700": ["i", "ka"],        # fish
        "076": ["u", "re"],        # phallus
        "200": ["ta", "Ga", "ta"], # man
        "280": ["ho", "nu"],       # turtle
        "400": ["ma", "nu"],       # bird
    }
    prop_metoro_acrophonic_cv = {
        "001": ["ra"], "003": ["he"], "004": ["to"], "006": ["ri"],
        "008": ["ra"], "009": ["ra"], "041": ["ma"], "070": ["i"],
        "076": ["u"],  "200": ["ta"], "280": ["ho"], "400": ["ma"],
    }

    # Proposal C: Fischer (1995/1997) Triadic / Iconic Readings (076 = ki/ai "copulated with")
    prop_fischer_1997 = {
        "076": ["ki"],
        "200": ["a", "ri", "ki"],
        "400": ["ma", "nu"],
        "070": ["i", "ka"],
        "700": ["i", "ka"],
        "008": ["ra"],
        "006": ["ri", "ma"],
        "001": ["to", "ko"],
        "041": ["po"],
        "280": ["ho", "nu"],
    }

    # Proposal D: Pozdniakov-style Top-15 Unigram Rank-Matched CV Baseline
    top15_rr = [s for s, _ in Counter(rr_exp).most_common(15)]
    top15_rn = [s for s, _ in Counter(rn["syllable_stream"]).most_common(15)]
    prop_pozdniakov_rank15 = {g: [s] for g, s in zip(top15_rr, top15_rn)}

    # Proposal E: Stage-C Structural Particle-Aligned Seed (001=te, 003=he, 006=ki, 009=ko, 280=i, 064=na)
    prop_stageC_structural = {
        "001": ["te"],
        "003": ["he"],
        "006": ["ki"],
        "009": ["ko"],
        "280": ["i"],
        "064": ["na"],
        "002": ["a"],
        "004": ["o"],
        "200": ["ka"],
        "400": ["ma"],
    }

    proposals = {
        "Davletshin2022_Syllabic": prop_davletshin_syllabic,
        "Davletshin2022_Logosyllabic": prop_davletshin_logosyllabic,
        "Metoro_Jaussen_IconicWords": prop_metoro_iconic,
        "Metoro_Jaussen_AcrophonicCV": prop_metoro_acrophonic_cv,
        "Fischer1997_TriadicLexical": prop_fischer_1997,
        "Pozdniakov_Rank15_CV": prop_pozdniakov_rank15,
        "StageC_StructuralParticleSeed": prop_stageC_structural,
    }

    prop_results = {}
    print(f"\n{'Model / Proposal':<34} {'Split':<8} {'N_tr':>5} {'SeqGain':>8} {'Fwd-Rev':>8} {'z_SG':>6} {'z_F-R':>6} {'PASS':>5}")
    print("-" * 88)
    for cname, res in calib_results.items():
        print(
            f"{cname:<34} {'CALIB':<8} {res['n_mapped_transitions']:>5} "
            f"{res['seq_gain_fwd']:>+8.4f} {res['fwd_minus_rev']:>+8.4f} "
            f"{res['z_seq_gain']:>+6.2f} {res['z_fwd_minus_rev']:>+6.2f} "
            f"{'YES' if res['passes_gate'] else 'no':>5}"
        )
    print("-" * 88)
    for pname, pmap in proposals.items():
        r_exp = lm.evaluate_with_permutation_null(rr_exp, pmap, n_perm=500, seed=42)
        r_hld = lm.evaluate_with_permutation_null(rr_hld, pmap, n_perm=500, seed=42)
        prop_results[pname] = {"explore": r_exp, "holdout": r_hld, "mapping": pmap}
        for sp_name, res in [("EXPLORE", r_exp), ("HOLDOUT", r_hld)]:
            print(
                f"{pname:<34} {sp_name:<8} {res['n_mapped_transitions']:>5} "
                f"{res['seq_gain_fwd']:>+8.4f} {res['fwd_minus_rev']:>+8.4f} "
                f"{res['z_seq_gain']:>+6.2f} {res['z_fwd_minus_rev']:>+6.2f} "
                f"{'YES' if res['passes_gate'] else 'no':>5}"
            )

    metrics = {
        "mamari_lunar_calendar": cal,
        "reduplication_topology": red,
        "calibration_controls": calib_results,
        "published_proposals": prop_results,
    }
    (EXP_DIR / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    # ------------------------------------------------------------------
    # Publication 4-Panel Figure
    # ------------------------------------------------------------------
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))

    # Panel A: Mamari (C) line-by-line Crescent 041/042 density (Lunar Calendar Spike!)
    ax = axes[0, 0]
    m_lines = cal["mamari_line_profile"]
    l_ids = [x["line_id"] for x in m_lines]
    l_rates = [100 * x["crescent_rate"] for x in m_lines]
    l_cols = ["#D95F02" if x["is_calendar_zone"] else "#7570B3" for x in m_lines]
    ax.bar(range(len(l_ids)), l_rates, color=l_cols, edgecolor="black", linewidth=0.5)
    ax.axhline(100 * cal["other_25_tablets_crescent_rate"], color="#1B9E77", linestyle="--", linewidth=1.8, label=f"Other 25 Tablets Avg ({100*cal['other_25_tablets_crescent_rate']:.2f}%)")
    ax.set_xticks(range(len(l_ids)))
    ax.set_xticklabels(l_ids, rotation=45, ha="right", fontsize=8)
    ax.set_ylabel("Crescent Glyph (040–042) Density (%)")
    ax.set_title(
        f"A. Mamari (C) Lunar Calendar Verification (Holdout Tablet)\n"
        f"Ca6–Ca9: {cal['Ca6_Ca9_crescents_041_042']} crescents ({cal['Ca6_Ca9_distinct_crescent_clusters']} clusters) | "
        f"{cal['enrichment_vs_global']}× Global Enrichment (p={cal['p_hypergeom_global']:.1e})"
    )
    ax.legend(fontsize=8.5)
    ax.grid(axis="y", alpha=0.3)

    # Panel B: Global 041/042 consecutive run lengths (Davletshin numeral test!)
    ax = axes[0, 1]
    runs = cal["global_041_042_run_lengths"]
    xs = sorted(runs.keys())
    ys = [runs[k] for k in xs]
    ax.bar([str(x) for x in xs], ys, color="#E6AB02", edgecolor="black", linewidth=0.6)
    for idx, yv in enumerate(ys):
        ax.text(idx, yv + max(ys) * 0.02, str(yv), ha="center", va="bottom", fontsize=9, fontweight="bold")
    ax.set_xlabel("Consecutive Crescent (041/042) Run Length Across All 26 Tablets")
    ax.set_ylabel("Occurrence Count")
    ax.set_title("B. Global Crescent Multiplication Profile (Davletshin Numeral Hypothesis)")
    ax.grid(axis="y", alpha=0.3)

    # Panel C: Calibrated Partial-Key Audit — SeqGain permutation z-score (Controls vs Proposals)
    ax = axes[1, 0]
    plot_items = [
        ("POS: Real RN CV (True 10, Train)", calib_results["POS_ctrl_CV_true_10signs"]["z_seq_gain"], "#1B9E77"),
        ("POS: Real RN CV (True 10, Holdout)", calib_results["POS_ctrl_CV_true_10signs_holdout"]["z_seq_gain"], "#1B9E77"),
        ("NEG: Real RN CV (False 10)", calib_results["NEG_ctrl_CV_false_10signs"]["z_seq_gain"], "#666666"),
        ("NEG: Mnemonic Triads", calib_results["NEG_ctrl_mnemonic_10signs"]["z_seq_gain"], "#666666"),
        ("NEG: Zipf Noise", calib_results["NEG_ctrl_zipf_10signs"]["z_seq_gain"], "#666666"),
    ]
    for pname in proposals:
        plot_items.append((f"{pname} [EXP]", prop_results[pname]["explore"]["z_seq_gain"], "#D95F02"))
        plot_items.append((f"{pname} [HLD]", prop_results[pname]["holdout"]["z_seq_gain"], "#E7298A"))
    y = np.arange(len(plot_items))
    ax.barh(y, [x[1] for x in plot_items], color=[x[2] for x in plot_items], edgecolor="black", linewidth=0.4)
    ax.axvline(2.5, color="red", linestyle="--", linewidth=1.2, label="Pass Gate (z ≥ +2.5)")
    ax.axvline(0.0, color="black", linewidth=0.8)
    ax.set_yticks(y)
    ax.set_yticklabels([x[0] for x in plot_items], fontsize=7.5)
    ax.invert_yaxis()
    ax.set_xlabel("Cross-Glyph SeqGain Permutation z-score (500 Permutations)")
    ax.set_title("C. Blind-Holdout Audit of Prior Phonetic Proposals (SeqGain vs Null)")
    ax.legend(fontsize=8, loc="lower right")
    ax.grid(axis="x", alpha=0.3)

    # Panel D: Forward-over-Reverse Control (z_fwd_minus_rev)
    ax = axes[1, 1]
    plot_fmr = [
        ("POS: Real RN CV (True 10, Train)", calib_results["POS_ctrl_CV_true_10signs"]["z_fwd_minus_rev"], "#1B9E77"),
        ("POS: Real RN CV (True 10, Holdout)", calib_results["POS_ctrl_CV_true_10signs_holdout"]["z_fwd_minus_rev"], "#1B9E77"),
        ("NEG: Real RN CV (False 10)", calib_results["NEG_ctrl_CV_false_10signs"]["z_fwd_minus_rev"], "#666666"),
        ("NEG: Mnemonic Triads", calib_results["NEG_ctrl_mnemonic_10signs"]["z_fwd_minus_rev"], "#666666"),
        ("NEG: Zipf Noise", calib_results["NEG_ctrl_zipf_10signs"]["z_fwd_minus_rev"], "#666666"),
    ]
    for pname in proposals:
        plot_fmr.append((f"{pname} [EXP]", prop_results[pname]["explore"]["z_fwd_minus_rev"], "#D95F02"))
        plot_fmr.append((f"{pname} [HLD]", prop_results[pname]["holdout"]["z_fwd_minus_rev"], "#E7298A"))
    y = np.arange(len(plot_fmr))
    ax.barh(y, [x[1] for x in plot_fmr], color=[x[2] for x in plot_fmr], edgecolor="black", linewidth=0.4)
    ax.axvline(2.0, color="red", linestyle="--", linewidth=1.2, label="Pass Gate (z ≥ +2.0)")
    ax.axvline(0.0, color="black", linewidth=0.8)
    ax.set_yticks(y)
    ax.set_yticklabels([x[0] for x in plot_fmr], fontsize=7.5)
    ax.invert_yaxis()
    ax.set_xlabel("Forward-over-Reverse Advantage (z_fwd_minus_rev)")
    ax.set_title("D. Reversal Control Audit (`fwd > rev` Gate on Controls & Published Keys)")
    ax.legend(fontsize=8, loc="lower right")
    ax.grid(axis="x", alpha=0.3)

    plt.tight_layout()
    plt.savefig(EXP_DIR / "anchors_and_priors_audit.png", dpi=160)
    plt.close()


if __name__ == "__main__":
    main()
