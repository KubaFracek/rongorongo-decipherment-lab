"""Experiment 01 (Stage B): Script Typology & Calibration Benchmark.

Quantitatively tests:
  1. Full writing encoding speech vs non-linguistic mnemonics / proto-writing (Sproat),
     calibrated against length-matched Old Rapa Nui CV, noisy CV, logosyllabic,
     mnemonic-triad, and Zipf-shuffled controls + real-world Polynesian & non-Polynesian scripts.
  2. Pure ~55-sign CV syllabary vs logosyllabic system (Heaps' beta, excess MI,
     tablet concentration permutation z-scores, H_L vs H_R asymmetry, candidate
     particle vs logogram/determinative classification).
  3. Linguistic reality of Rongorongo ligature boundaries (within-ligature vs
     across-ligature mutual information & entropy).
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

from src.rongorongo_corpus import load_unified_corpus, get_tablet_sequence
from src.polynesian_corpora import (
    load_full_rapanui_corpus,
    load_polynesian_comparanda,
    load_non_polynesian_comparanda,
    make_calibrated_controls,
)

EXP_DIR = pathlib.Path(__file__).resolve().parent


def entropy_from_counts(counts: Counter) -> float:
    tot = sum(counts.values())
    if tot == 0:
        return 0.0
    h = 0.0
    for c in counts.values():
        p = c / tot
        h -= p * math.log2(p)
    return h


def conditional_bigram_entropy(seq: List[str]) -> Tuple[float, float, float]:
    """Return (H1, H(X_t|X_{t-1}), MI = H1 - H_cond) in bits."""
    if len(seq) < 2:
        return 0.0, 0.0, 0.0
    c1 = Counter(seq)
    h1 = entropy_from_counts(c1)
    c2 = Counter(zip(seq[:-1], seq[1:]))
    h2 = entropy_from_counts(c2)
    h_cond = h2 - h1
    mi = h1 - h_cond
    return h1, h_cond, mi


def shuffle_null_mi(seq: List[str], n_shuf: int = 10, seed: int = 42) -> Tuple[float, float]:
    """Compute finite-sample null MI by shuffling the exact sequence."""
    rng = random.Random(seed)
    vals = []
    s = list(seq)
    for _ in range(n_shuf):
        rng.shuffle(s)
        _, _, mi = conditional_bigram_entropy(s)
        vals.append(mi)
    return float(np.mean(vals)), float(np.std(vals))


def heaps_exponent(seq: List[str]) -> float:
    """Fit Heaps' Law V(N) = K * N^beta via log-log OLS on 25 log-spaced prefixes."""
    n = len(seq)
    if n < 100:
        return 0.0
    pts = sorted(set(int(x) for x in np.geomspace(50, n, 25)))
    xs, ys = [], []
    seen = set()
    pos = 0
    for target in pts:
        while pos < target:
            seen.add(seq[pos])
            pos += 1
        xs.append(math.log(target))
        ys.append(math.log(max(1, len(seen))))
    slope, _, _, _, _ = stats.linregress(xs, ys)
    return float(slope)


def sproat_repetition_metrics(seq: List[str]) -> Dict[str, float]:
    """Compute Sproat (2014) local repetition & n-gram repeatability indicators."""
    n = len(seq)
    if n < 10:
        return {}
    # Immediate repetition AA (lag 1), lag-2 ABA, and local window k=5 repeat rate
    aa_rate = sum(1 for i in range(n - 1) if seq[i] == seq[i + 1]) / (n - 1)
    aba_rate = sum(1 for i in range(n - 2) if seq[i] == seq[i + 2]) / (n - 2)
    abab_rate = (
        sum(1 for i in range(n - 3) if seq[i] == seq[i + 2] and seq[i + 1] == seq[i + 3] and seq[i] != seq[i + 1])
        / max(1, n - 3)
    )
    win5_rate = sum(1 for i in range(1, n) if seq[i] in seq[max(0, i - 5) : i]) / (n - 1)

    # Expected baseline under unigram independence
    c1 = Counter(seq)
    p2 = sum((c / n) ** 2 for c in c1.values())
    aa_ratio = aa_rate / max(1e-9, p2)
    aba_ratio = aba_rate / max(1e-9, p2)

    # 3-gram and 4-gram token coverage of repeated n-grams (count >= 2)
    c3 = Counter(tuple(seq[i : i + 3]) for i in range(n - 2))
    c4 = Counter(tuple(seq[i : i + 4]) for i in range(n - 3))
    rep3_toks = sum(v for v in c3.values() if v >= 2) / max(1, n - 2)
    rep4_toks = sum(v for v in c4.values() if v >= 2) / max(1, n - 3)

    return {
        "aa_rate": round(aa_rate, 5),
        "aa_over_null": round(aa_ratio, 3),
        "aba_rate": round(aba_rate, 5),
        "aba_over_null": round(aba_ratio, 3),
        "abab_rate": round(abab_rate, 5),
        "win5_repeat_rate": round(win5_rate, 4),
        "rep3_coverage": round(rep3_toks, 4),
        "rep4_coverage": round(rep4_toks, 4),
    }


def left_right_entropy_profile(seq: List[str], min_count: int = 20) -> Dict[str, object]:
    """Compute per-sign H_L (entropy of left neighbor) vs H_R (entropy of right neighbor)
    and corpus-level directional asymmetry."""
    left_ctx = defaultdict(Counter)
    right_ctx = defaultdict(Counter)
    for a, b in zip(seq[:-1], seq[1:]):
        right_ctx[a][b] += 1
        left_ctx[b][a] += 1
    c1 = Counter(seq)
    per_sign = {}
    diffs = []
    abs_diffs = []
    for s, cnt in c1.most_common():
        if cnt < min_count:
            continue
        hl = entropy_from_counts(left_ctx[s])
        hr = entropy_from_counts(right_ctx[s])
        d = hl - hr
        per_sign[s] = {
            "count": cnt,
            "H_L": round(hl, 3),
            "H_R": round(hr, 3),
            "H_L_minus_H_R": round(d, 3),
        }
        diffs.append(d)
        abs_diffs.append(abs(d))
    return {
        "n_signs_tested": len(per_sign),
        "mean_abs_HL_minus_HR": round(float(np.mean(abs_diffs)), 4) if abs_diffs else 0.0,
        "std_HL_minus_HR": round(float(np.std(diffs)), 4) if diffs else 0.0,
        "max_abs_HL_minus_HR": round(float(np.max(abs_diffs)), 4) if abs_diffs else 0.0,
        "per_sign": per_sign,
    }


def tablet_concentration_diagnostic(
    tablets_seqs: List[List[str]],
    min_count: int = 15,
    n_perm: int = 100,
    seed: int = 42,
) -> Dict[str, object]:
    """Test whether signs concentrate on specific tablets far beyond a homogeneous CV null.

    Uses Herfindahl concentration HHI_s = sum_t (n_{s,t} / n_s)^2 compared to a permutation
    null where all tokens are randomly redistributed across tablets preserving exact tablet lengths!
    In a pure CV syllabary, HHI excess z-score is near 0; in a logosyllabic/topic-bound script,
    logograms show massive positive z-scores!
    """
    rng = random.Random(seed)
    lengths = [len(t) for t in tablets_seqs if len(t) >= 30]
    filtered = [t for t in tablets_seqs if len(t) >= 30]
    if len(filtered) < 3:
        return {"n_eligible_signs": 0, "mean_hhi_z": 0.0, "median_hhi_z": 0.0, "p90_hhi_z": 0.0, "frac_z_gt_3": 0.0, "top_concentrated": []}

    flat = [x for t in filtered for x in t]
    tot_counts = Counter(flat)
    elig = [s for s, c in tot_counts.items() if c >= min_count]

    def calc_hhi(seqs: List[List[str]]) -> Dict[str, float]:
        per_t = [Counter(t) for t in seqs]
        out = {}
        for s in elig:
            ns = tot_counts[s]
            out[s] = sum((pt[s] / ns) ** 2 for pt in per_t)
        return out

    obs = calc_hhi(filtered)
    null_samples = {s: [] for s in elig}
    buf = list(flat)
    for _ in range(n_perm):
        rng.shuffle(buf)
        perm_seqs = []
        p = 0
        for L in lengths:
            perm_seqs.append(buf[p : p + L])
            p += L
        h = calc_hhi(perm_seqs)
        for s in elig:
            null_samples[s].append(h[s])

    z_scores = {}
    for s in elig:
        mu = float(np.mean(null_samples[s]))
        sd = float(np.std(null_samples[s])) + 1e-9
        z_scores[s] = (obs[s] - mu) / sd

    zs = list(z_scores.values())
    top_conc = sorted(
        [(s, tot_counts[s], round(obs[s], 3), round(z_scores[s], 2)) for s in elig],
        key=lambda x: -x[3],
    )[:20]
    return {
        "n_eligible_signs": len(elig),
        "mean_hhi_z": round(float(np.mean(zs)), 3) if zs else 0.0,
        "median_hhi_z": round(float(np.median(zs)), 3) if zs else 0.0,
        "p90_hhi_z": round(float(np.percentile(zs, 90)), 3) if zs else 0.0,
        "frac_z_gt_3": round(sum(1 for z in zs if z > 3.0) / max(1, len(zs)), 4),
        "top_concentrated": top_conc,
    }


def ligature_boundary_information_test(unified: dict) -> Dict[str, object]:
    """Direct quantitative test of whether Rongorongo ligature boundaries encode linguistic structure!

    Compares transitions `(g_i, g_{i+1})` strictly INSIDE a ligature vs strictly ACROSS
    a ligature/separate-glyph boundary (`link == '-'`).
    """
    inside_pairs = []
    across_pairs = []
    inside_core = []
    across_core = []
    from src.rongorongo_corpus import to_pozdniakov_core

    for td in unified.values():
        for ln in td.lines:
            evs = [e for e in ln.events if e.base_code is not None]
            for i in range(len(evs) - 1):
                a, b = evs[i], evs[i + 1]
                pair = (a.base_code, b.base_code)
                cpair = (to_pozdniakov_core(a.base_code), to_pozdniakov_core(b.base_code))
                if a.link_after in (".", ":", ";", "+"):
                    inside_pairs.append(pair)
                    inside_core.append(cpair)
                else:
                    across_pairs.append(pair)
                    across_core.append(cpair)

    def pair_mi(pairs: List[Tuple[str, str]], n_shuf: int = 10, seed: int = 42):
        c_ab = Counter(pairs)
        c_a = Counter(a for a, _ in pairs)
        c_b = Counter(b for _, b in pairs)
        ha = entropy_from_counts(c_a)
        hb = entropy_from_counts(c_b)
        hab = entropy_from_counts(c_ab)
        mi = ha + hb - hab
        # Shuffle right elements to get finite-sample bias
        rng = random.Random(seed)
        lefts = [a for a, _ in pairs]
        rights = [b for _, b in pairs]
        nulls = []
        for _ in range(n_shuf):
            rng.shuffle(rights)
            c_n = Counter(zip(lefts, rights))
            nulls.append(ha + hb - entropy_from_counts(c_n))
        mi_null = float(np.mean(nulls))
        return {
            "n_transitions": len(pairs),
            "unique_pairs": len(c_ab),
            "H_left": round(ha, 4),
            "H_right": round(hb, 4),
            "H_cond_right_given_left": round(hab - ha, 4),
            "MI_raw": round(mi, 4),
            "MI_null": round(mi_null, 4),
            "excess_MI": round(mi - mi_null, 4),
            "top10_pairs": [(f"{a}.{b}", c) for (a, b), c in c_ab.most_common(10)],
        }

    in_m = pair_mi(inside_pairs)
    ac_m = pair_mi(across_pairs)
    in_c = pair_mi(inside_core)
    ac_c = pair_mi(across_core)

    return {
        "decomposed_barthel": {
            "inside_ligature": in_m,
            "across_boundary": ac_m,
            "excess_MI_ratio_inside_over_across": round(in_m["excess_MI"] / max(1e-6, ac_m["excess_MI"]), 3),
        },
        "reduced_core": {
            "inside_ligature": in_c,
            "across_boundary": ac_c,
            "excess_MI_ratio_inside_over_across": round(in_c["excess_MI"] / max(1e-6, ac_c["excess_MI"]), 3),
        },
    }


def analyze_corpus_suite(name: str, tablets_seqs: List[List[str]], seed: int = 42) -> Dict[str, object]:
    flat = [x for t in tablets_seqs for x in t]
    h1, h_cond, mi_raw = conditional_bigram_entropy(flat)
    mi_null, mi_null_sd = shuffle_null_mi(flat, n_shuf=10, seed=seed)
    excess_mi = mi_raw - mi_null
    beta = heaps_exponent(flat)
    sproat = sproat_repetition_metrics(flat)
    lr = left_right_entropy_profile(flat, min_count=20)
    conc = tablet_concentration_diagnostic(tablets_seqs, min_count=15, n_perm=80, seed=seed)
    return {
        "name": name,
        "N": len(flat),
        "V": len(set(flat)),
        "H1": round(h1, 4),
        "H_cond": round(h_cond, 4),
        "MI_raw": round(mi_raw, 4),
        "MI_null": round(mi_null, 4),
        "excess_MI": round(excess_mi, 4),
        "excess_MI_norm": round(excess_mi / max(1e-6, h1), 4),
        "heaps_beta": round(beta, 4),
        "sproat": sproat,
        "lr_asymmetry": {
            "mean_abs_HL_minus_HR": lr["mean_abs_HL_minus_HR"],
            "std_HL_minus_HR": lr["std_HL_minus_HR"],
            "max_abs_HL_minus_HR": lr["max_abs_HL_minus_HR"],
        },
        "tablet_concentration": {
            "mean_hhi_z": conc["mean_hhi_z"],
            "median_hhi_z": conc["median_hhi_z"],
            "p90_hhi_z": conc["p90_hhi_z"],
            "frac_z_gt_3": conc["frac_z_gt_3"],
        },
    }


def main():
    config = {
        "experiment": "exp01_script_typology",
        "seed": 42,
        "evaluation_scope": "Full corpus structural typology (phonetics-free) + separate exploration-only check",
        "controls": [
            "ctrl_cv_syllabary (Old Rapa Nui CV, exact tablet lengths)",
            "ctrl_cv_noisy (Old Rapa Nui CV + 25% graphic allography on top 15 signs)",
            "ctrl_logosyllabic (Old Rapa Nui CV + 60 content-root logograms + complements)",
            "ctrl_mnemonic_triads (Sproat-type non-linguistic ritual/triad cue system)",
            "ctrl_zipf_noise (Rongorongo exact unigram distribution shuffled)",
        ],
    }
    (EXP_DIR / "config.json").write_text(json.dumps(config, indent=2), encoding="utf-8")

    unified = load_unified_corpus()
    rn = load_full_rapanui_corpus(keep_glottal=False)
    poly_comp = load_polynesian_comparanda()
    non_poly = load_non_polynesian_comparanda()

    codes = sorted(unified.keys())
    rr_intact = [get_tablet_sequence(unified[c], "intact") for c in codes]
    rr_decomp = [get_tablet_sequence(unified[c], "decomposed") for c in codes]
    rr_core = [get_tablet_sequence(unified[c], "reduced_core") for c in codes]
    rr_p52 = [get_tablet_sequence(unified[c], "reduced_p52") for c in codes]

    target_lengths = [len(s) for s in rr_decomp]
    flat_decomp = [x for t in rr_decomp for x in t]
    controls = make_calibrated_controls(rn["words_syl"], target_lengths, flat_decomp, seed=42)

    # Slice real-world comparanda into pseudo-tablets matching Rongorongo lengths for fair HHI/typology
    def slice_real(stream: List[str], max_n: int = 14325) -> List[List[str]]:
        s = stream[:max_n]
        res = []
        pos = 0
        for L in target_lengths:
            if pos >= len(s):
                break
            res.append(s[pos : pos + L])
            pos += L
        return res

    # Also build authentic chapter-grouped Old Rapa Nui (real thematic chapters, NOT contiguous slices!)
    # so we see REAL topic concentration in natural Old Rapa Nui CV vs natural Old Rapa Nui words!
    rn_chapter_cv = []
    rn_chapter_words = []
    from src.polynesian_corpora import text_to_cv_stream
    for ch in rn["chapters"]:
        syls, wsyls = text_to_cv_stream(ch["rapanui_text"], keep_glottal=False)
        if len(syls) >= 80:
            rn_chapter_cv.append(syls)
            rn_chapter_words.append(["".join(w) for w in wsyls])

    suites = [
        ("RR_intact", rr_intact),
        ("RR_decomposed", rr_decomp),
        ("RR_reduced_core", rr_core),
        ("RR_reduced_p52", rr_p52),
        ("ctrl_cv_syllabary", controls["ctrl_cv_syllabary"]),
        ("ctrl_cv_noisy", controls["ctrl_cv_noisy"]),
        ("ctrl_logosyllabic", controls["ctrl_logosyllabic"]),
        ("ctrl_mnemonic_triads", controls["ctrl_mnemonic_triads"]),
        ("ctrl_zipf_noise", controls["ctrl_zipf_noise"]),
        ("real_RapaNui_CV_chapters", rn_chapter_cv[:26]),
        ("real_RapaNui_WORDS_chapters", rn_chapter_words[:26]),
    ]
    if "maori_udhr" in poly_comp:
        suites.append(("real_Maori_CV", slice_real(poly_comp["maori_udhr"])))
    if "tahitian_udhr" in poly_comp:
        suites.append(("real_Tahitian_CV", slice_real(poly_comp["tahitian_udhr"])))
    if "linear_b_syl" in non_poly:
        suites.append(("real_LinearB_syl", slice_real(non_poly["linear_b_syl"])))
    if "linear_elamite" in non_poly:
        suites.append(("real_LinearElamite", slice_real(non_poly["linear_elamite"])))
    if "middle_egyptian_words" in non_poly:
        suites.append(("real_MiddleEgyptian_words", slice_real(non_poly["middle_egyptian_words"])))

    results = {}
    print(f"{'Corpus':<28} {'N':>6} {'V':>5} {'H1':>5} {'ExMI':>6} {'Beta':>5} {'AA/n':>5} {'ABAB':>6} {'Rep3':>5} {'|dHL|':>5} {'HHIz':>5}")
    print("-" * 98)
    for name, seqs in suites:
        res = analyze_corpus_suite(name, seqs, seed=42)
        results[name] = res
        sp = res["sproat"]
        print(
            f"{name:<28} {res['N']:>6} {res['V']:>5} {res['H1']:>5.2f} "
            f"{res['excess_MI']:>6.3f} {res['heaps_beta']:>5.3f} "
            f"{sp['aa_over_null']:>5.2f} {sp['abab_rate']:>6.4f} "
            f"{sp['rep3_coverage']:>5.3f} {res['lr_asymmetry']['mean_abs_HL_minus_HR']:>5.3f} "
            f"{res['tablet_concentration']['mean_hhi_z']:>5.2f}"
        )

    # Detailed per-sign diagnostics for Rongorongo reduced_core & decomposed (particles vs logograms!)
    rr_core_flat = [x for t in rr_core for x in t]
    lr_core = left_right_entropy_profile(rr_core_flat, min_count=30)
    conc_core = tablet_concentration_diagnostic(rr_core, min_count=20, n_perm=100, seed=42)
    lr_rn_cv = left_right_entropy_profile(rn["syllable_stream"][:15000], min_count=30)

    # Ligature boundary information test
    lig_test = ligature_boundary_information_test(unified)
    print("\n=== LIGATURE BOUNDARY INFORMATION TEST (Aug 2026 Hypothesis) ===")
    for rep in ("decomposed_barthel", "reduced_core"):
        d = lig_test[rep]
        print(
            f"  [{rep}] Inside ligature excess MI = {d['inside_ligature']['excess_MI']:.4f} bits "
            f"(N={d['inside_ligature']['n_transitions']}) vs Across boundary = {d['across_boundary']['excess_MI']:.4f} bits "
            f"(N={d['across_boundary']['n_transitions']}) -> Ratio = {d['excess_MI_ratio_inside_over_across']:.2f}x"
        )

    # Candidate structural sign roles on RR_reduced_core
    # Compare high-frequency low-concentration asymmetric signs (particle/affix candidates)
    # vs high-concentration signs (topic/logogram candidates)
    c_core = Counter(rr_core_flat)
    aa_per_sign = Counter()
    for a, b in zip(rr_core_flat[:-1], rr_core_flat[1:]):
        if a == b:
            aa_per_sign[a] += 1
    sign_roles = []
    conc_map = {s: z for s, _, _, z in conc_core["top_concentrated"]}
    # Recompute z for all eligible signs cleanly
    for s, info in lr_core["per_sign"].items():
        cnt = info["count"]
        aa_r = aa_per_sign[s] / cnt
        sign_roles.append(
            {
                "sign": s,
                "count": cnt,
                "rel_freq": round(cnt / len(rr_core_flat), 4),
                "H_L": info["H_L"],
                "H_R": info["H_R"],
                "H_L_minus_H_R": info["H_L_minus_H_R"],
                "self_repeat_rate": round(aa_r, 4),
            }
        )
    # Top asymmetric signs (strongest |H_L - H_R|)
    top_asym_signs = sorted(sign_roles, key=lambda x: -abs(x["H_L_minus_H_R"]))[:20]

    # Save metrics
    metrics = {
        "typology_table": results,
        "ligature_boundary_test": lig_test,
        "top_concentrated_rr_core": conc_core["top_concentrated"],
        "top_asymmetric_rr_core": top_asym_signs,
        "rapanui_cv_top_asymmetric": sorted(
            [
                {"syl": k, **v}
                for k, v in lr_rn_cv["per_sign"].items()
            ],
            key=lambda x: -abs(x["H_L_minus_H_R"]),
        )[:15],
    }
    (EXP_DIR / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    # ------------------------------------------------------------------
    # Publication Figure: 4-Panel Script Typology Phase Space
    # ------------------------------------------------------------------
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))

    cat_colors = {
        "RR_": "#D95F02",
        "ctrl_cv": "#1B9E77",
        "ctrl_logo": "#7570B3",
        "ctrl_mnem": "#E7298A",
        "ctrl_zipf": "#666666",
        "real_Rapa": "#1F78B4",
        "real_Maori": "#1F78B4",
        "real_Tahi": "#1F78B4",
        "real_Line": "#A6761D",
        "real_Midd": "#A6761D",
    }

    def color_for(k: str) -> str:
        for pref, col in cat_colors.items():
            if k.startswith(pref):
                return col
        return "#333333"

    # Panel A: Excess MI vs Heaps' beta (Writing vs Mnemonics vs Syllabary vs Logosyllabary!)
    ax = axes[0, 0]
    for k, r in results.items():
        col = color_for(k)
        mk = "*" if k.startswith("RR_") else ("s" if k.startswith("ctrl_") else "o")
        sz = 180 if k.startswith("RR_") else 90
        ax.scatter(r["heaps_beta"], r["excess_MI"], c=col, marker=mk, s=sz, edgecolor="black", linewidth=0.6, zorder=4)
        ax.annotate(k, (r["heaps_beta"], r["excess_MI"]), textcoords="offset points", xytext=(5, 4), fontsize=7.5)
    ax.set_xlabel("Heaps' Law Exponent β  (Low = Closed Syllabary, High = Open / Logographic)")
    ax.set_ylabel("Excess Bigram Mutual Information ΔMI (bits, shuffle-corrected)")
    ax.set_title("A. Script Typology Phase Space: Inventory Productivity (β) vs Sequential Binding (ΔMI)")
    ax.grid(alpha=0.3)

    # Panel B: Sproat Repetition vs 3-gram Repeatability (Full Writing vs Mnemonics!)
    ax = axes[0, 1]
    for k, r in results.items():
        col = color_for(k)
        mk = "*" if k.startswith("RR_") else ("s" if k.startswith("ctrl_") else "o")
        sz = 180 if k.startswith("RR_") else 90
        ax.scatter(
            r["sproat"]["rep3_coverage"],
            r["sproat"]["aa_over_null"],
            c=col,
            marker=mk,
            s=sz,
            edgecolor="black",
            linewidth=0.6,
            zorder=4,
        )
        ax.annotate(k, (r["sproat"]["rep3_coverage"], r["sproat"]["aa_over_null"]), textcoords="offset points", xytext=(5, 3), fontsize=7.5)
    ax.axhline(1.0, color="gray", linestyle="--", alpha=0.6, label="AA = Unigram Independence (1.0x)")
    ax.set_xlabel("Repeated 3-gram Token Coverage (Phrase Formulaicity)")
    ax.set_ylabel("Immediate Self-Repetition AA / Unigram Null")
    ax.set_title("B. Sproat Diagnostic: Formulaic Repetition vs Immediate Reduplication (AA)")
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3)

    # Panel C: Tablet Concentration HHI z-score (Pure CV vs Logosyllabic!)
    ax = axes[1, 0]
    plot_keys = [
        "ctrl_zipf_noise",
        "ctrl_cv_syllabary",
        "ctrl_cv_noisy",
        "real_RapaNui_CV_chapters",
        "ctrl_logosyllabic",
        "real_RapaNui_WORDS_chapters",
        "ctrl_mnemonic_triads",
        "RR_reduced_p52",
        "RR_reduced_core",
        "RR_decomposed",
        "RR_intact",
    ]
    plot_keys = [k for k in plot_keys if k in results]
    vals = [results[k]["tablet_concentration"]["mean_hhi_z"] for k in plot_keys]
    cols = [color_for(k) for k in plot_keys]
    y_pos = np.arange(len(plot_keys))
    ax.barh(y_pos, vals, color=cols, edgecolor="black", linewidth=0.5)
    ax.set_yticks(y_pos)
    ax.set_yticklabels(plot_keys, fontsize=8.5)
    ax.axvline(0, color="black", linewidth=0.8)
    ax.set_xlabel("Mean Sign Tablet-Concentration Excess z-score (HHI vs Permutation Null)")
    ax.set_title("C. Pure CV Syllabary vs Logosyllabic/Thematic Concentration")
    ax.grid(axis="x", alpha=0.3)

    # Panel D: Ligature Boundary Information Test & H_L vs H_R Asymmetry
    ax = axes[1, 1]
    labels = [
        "Decomp.\nInside Lig.",
        "Decomp.\nAcross Bnd.",
        "Core\nInside Lig.",
        "Core\nAcross Bnd.",
    ]
    mi_vals = [
        lig_test["decomposed_barthel"]["inside_ligature"]["excess_MI"],
        lig_test["decomposed_barthel"]["across_boundary"]["excess_MI"],
        lig_test["reduced_core"]["inside_ligature"]["excess_MI"],
        lig_test["reduced_core"]["across_boundary"]["excess_MI"],
    ]
    bar_cols = ["#D95F02", "#1B9E77", "#E6AB02", "#66A61E"]
    bars = ax.bar(labels, mi_vals, color=bar_cols, edgecolor="black", linewidth=0.6)
    for b, v in zip(bars, mi_vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.02, f"{v:.3f} b", ha="center", va="bottom", fontsize=9, fontweight="bold")
    ax.set_ylabel("Excess Bigram Mutual Information ΔMI (bits)")
    ax.set_title(
        f"D. Ligature Boundary Test: Inside vs Across Ligatures\n"
        f"(Decomposed Ratio = {lig_test['decomposed_barthel']['excess_MI_ratio_inside_over_across']:.2f}x | "
        f"Core Ratio = {lig_test['reduced_core']['excess_MI_ratio_inside_over_across']:.2f}x)"
    )
    ax.grid(axis="y", alpha=0.3)

    plt.tight_layout()
    plt.savefig(EXP_DIR / "script_typology_phase_space.png", dpi=160)
    plt.close()

    print("\nTop 10 Most Tablet-Concentrated Signs (RR_reduced_core):")
    for row in conc_core["top_concentrated"][:10]:
        print(" ", row)
    print("\nTop 10 Most Directional-Asymmetric Signs (RR_reduced_core, H_L - H_R):")
    for row in top_asym_signs[:10]:
        print(" ", row)
    print("\nTop 10 Directional-Asymmetric Syllables in Authentic Old Rapa Nui CV:")
    for row in metrics["rapanui_cv_top_asymmetric"][:10]:
        print(" ", row)


if __name__ == "__main__":
    main()
