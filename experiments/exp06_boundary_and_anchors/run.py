"""Experiment 06 (Stage E-3 / Stage F): Artifact Falsification Check, Anchored-Decipherment
Phase Transition, and Dual-Axis Information-Theoretic Boundary for Rongorongo.

Three decisive final quantitative investigations:
  1. Artifact check on exp05's two borderline signals (`RR_p52_ProseOnly -> RN_Chant` z_FR=+3.12
     and `RR_LigatureInternal -> RN_WordInt` TeF-R=+1.103): compare against exact REV mirrors,
     unsplit `decomposed`/`emp_collapsed` ProseOnly, and non-Polynesian Linear B controls!
  2. Anchored-Decipherment Phase Transition: how many externally verified phonetic anchors
     (K_anchors = 0, 3, 5, 8, 12, 16) are required to unlock the remaining free CV syllabograms
     in a 50% or 65% logosyllabic Old Rapa Nui script of exact Rongorongo corpus length?
  3. Allographic-Noise Boundary Sweep (0% -> 75% graphic allograph splitting on pure Old Rapa Nui
     CV) to map the exact 2D information-theoretic frontier (logogram fraction x catalog noise)
     bounding Rongorongo's encoding regime.
"""
from __future__ import annotations

import json
import math
import pathlib
import random
import sys
from collections import Counter
from typing import Dict, List, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from src.rongorongo_corpus import load_unified_corpus, get_tablet_sequence
from src.polynesian_corpora import (
    load_full_rapanui_corpus,
    load_non_polynesian_comparanda,
)
from experiments.exp04_cv_grid_solver.run import (
    build_lang_matrices,
    build_cipher_matrices,
    eval_mapping,
    run_benchmark_case,
    apply_empirical_allograph_collapse,
)
from experiments.exp05_hybrid_logosyllabic_solver.run import (
    build_word_internal_lang_matrices,
    extract_ligature_pairs_by_split,
    solve_pairs_case,
    make_logosyllabic_sweep_stream,
)

EXP_DIR = pathlib.Path(__file__).resolve().parent
PROC_DIR = ROOT / "data" / "processed"


def solve_sa_anchored(
    cmat: dict,
    lmat: dict,
    locked_pairs: Dict[int, int],  # cipher_idx -> lang_idx (pinned!)
    lam_kl: float = 0.8,
    lam_red: float = 0.05,
    n_steps: int = 20000,
    seed: int = 0,
) -> Tuple[np.ndarray, float]:
    """Fast O(K) SA + 2-opt polish where `locked_pairs` are pinned to known external anchors
    and ONLY the remaining free cipher/language slots are swapped!"""
    rng = np.random.default_rng(seed)
    K = lmat["K"]
    T = np.ascontiguousarray(cmat["T"], dtype=np.float64)
    TT = np.ascontiguousarray(cmat["T"].T, dtype=np.float64)
    R = np.ascontiguousarray(cmat["R"], dtype=np.float64)
    RT = np.ascontiguousarray(cmat["R"].T, dtype=np.float64)
    q1 = np.ascontiguousarray(cmat["q1"], dtype=np.float64)
    M = np.ascontiguousarray(lmat["pmi"], dtype=np.float64)
    MT = np.ascontiguousarray(lmat["pmi"].T, dtype=np.float64)
    Rm = np.ascontiguousarray(lmat["abab_pmi"], dtype=np.float64)
    RmT = np.ascontiguousarray(lmat["abab_pmi"].T, dtype=np.float64)
    log_p1 = np.ascontiguousarray(lmat["log_p1"], dtype=np.float64)
    use_red = (lam_red > 0.0) and (cmat["n_abab"] > 0)

    free_c = [i for i in range(K) if i not in locked_pairs]
    locked_l = set(locked_pairs.values())
    free_l = [j for j in range(K) if j not in locked_l]
    rng.shuffle(free_l)

    perm = np.zeros(K, dtype=np.int64)
    for ci, li in locked_pairs.items():
        perm[ci] = li
    for ci, li in zip(free_c, free_l):
        perm[ci] = li

    nf = len(free_c)
    if nf < 2:
        return perm, eval_mapping(perm, cmat, lmat, lam_kl, lam_red)["obj"]

    cur = eval_mapping(perm, cmat, lmat, lam_kl, lam_red)["obj"]
    best_perm = perm.copy()
    best_sc = cur

    t_start, t_end = 0.12, 0.0005
    decay = (t_end / t_start) ** (1.0 / max(1, n_steps))
    temp = t_start

    free_arr = np.array(free_c, dtype=np.int64)
    ii_idx = rng.integers(0, nf, size=n_steps)
    jj_idx = rng.integers(0, nf - 1, size=n_steps)
    jj_idx = np.where(jj_idx >= ii_idx, jj_idx + 1, jj_idx)
    uu = rng.random(size=n_steps)

    for step in range(n_steps):
        a = int(free_arr[ii_idx[step]])
        b = int(free_arr[jj_idx[step]])
        pa = int(perm[a])
        pb = int(perm[b])
        dM_row = M[pb] - M[pa]
        dM_col = MT[pb] - MT[pa]
        d_seq = float(np.dot(T[a] - T[b], dM_row[perm]) + np.dot(TT[a] - TT[b], dM_col[perm]))
        corr = M[pa, pa] + M[pb, pb] - M[pa, pb] - M[pb, pa]
        d_seq += (T[a, a] + T[b, b] - T[a, b] - T[b, a]) * corr
        d_kl = lam_kl * (q1[a] - q1[b]) * (log_p1[pb] - log_p1[pa])
        d_red = 0.0
        if use_red:
            dR_row = Rm[pb] - Rm[pa]
            dR_col = RmT[pb] - RmT[pa]
            d_red = float(np.dot(R[a] - R[b], dR_row[perm]) + np.dot(RT[a] - RT[b], dR_col[perm]))
            rcorr = Rm[pa, pa] + Rm[pb, pb] - Rm[pa, pb] - Rm[pb, pa]
            d_red += (R[a, a] + R[b, b] - R[a, b] - R[b, a]) * rcorr
        delta = d_seq + d_kl + lam_red * d_red
        if delta >= 0.0 or uu[step] < math.exp(delta / temp):
            perm[a] = pb
            perm[b] = pa
            cur += delta
            if cur > best_sc:
                best_sc = cur
                best_perm = perm.copy()
        temp *= decay

    # 2-opt polish on free_c only
    perm = best_perm.copy()
    cur = best_sc
    for _ in range(12):
        improved = False
        for ia in range(nf - 1):
            a = int(free_arr[ia])
            for ib in range(ia + 1, nf):
                b = int(free_arr[ib])
                pa, pb = int(perm[a]), int(perm[b])
                dM_row = M[pb] - M[pa]
                dM_col = MT[pb] - MT[pa]
                d_seq = float(np.dot(T[a] - T[b], dM_row[perm]) + np.dot(TT[a] - TT[b], dM_col[perm]))
                corr = M[pa, pa] + M[pb, pb] - M[pa, pb] - M[pb, pa]
                d_seq += (T[a, a] + T[b, b] - T[a, b] - T[b, a]) * corr
                d_kl = lam_kl * (q1[a] - q1[b]) * (log_p1[pb] - log_p1[pa])
                d_red = 0.0
                if use_red:
                    dR_row = Rm[pb] - Rm[pa]
                    dR_col = RmT[pb] - RmT[pa]
                    d_red = float(np.dot(R[a] - R[b], dR_row[perm]) + np.dot(RT[a] - RT[b], dR_col[perm]))
                    rcorr = Rm[pa, pa] + Rm[pb, pb] - Rm[pa, pb] - Rm[pb, pa]
                    d_red += (R[a, a] + R[b, b] - R[a, b] - R[b, a]) * rcorr
                delta = d_seq + d_kl + lam_red * d_red
                if delta > 1e-8:
                    perm[a] = pb
                    perm[b] = pa
                    cur += delta
                    improved = True
        if not improved:
            break
    return perm, float(cur)


def make_allograph_noise_stream(cv_stream: List[str], split_rate: float, seed: int = 42) -> List[str]:
    """Simulate unresolved catalog allography: with probability `split_rate`, an occurrence of any
    sign is written using a separate catalog code `s_v2` (or `s_v3` when split_rate > 0.5)."""
    rng = random.Random(seed)
    out = []
    for s in cv_stream:
        u = rng.random()
        if u < split_rate:
            out.append(f"{s}_v2" if (split_rate <= 0.5 or u < split_rate * 0.65) else f"{s}_v3")
        else:
            out.append(s)
    return out


def main():
    config = {
        "experiment": "exp06_boundary_and_anchors",
        "seed": 42,
    }
    (EXP_DIR / "config.json").write_text(json.dumps(config, indent=2), encoding="utf-8")

    unified = load_unified_corpus()
    splits = json.loads((PROC_DIR / "splits.json").read_text(encoding="utf-8"))
    emp_allo = json.loads((PROC_DIR / "empirical_allographs.json").read_text(encoding="utf-8"))
    rn = load_full_rapanui_corpus(keep_glottal=False)
    non_poly = load_non_polynesian_comparanda()

    words_all = rn["words_syl"]
    split_w = int(len(words_all) * 0.72)
    lm_words = words_all[:split_w]
    ctrl_words = words_all[split_w:]

    lm_rn_std = build_lang_matrices([s for w in lm_words for s in w], top_k=49, alpha=0.5)
    lm_words_no_tehe = [w for w in lm_words if "".join(w) not in ("te", "he")]
    lm_rn_chant = build_lang_matrices([s for w in lm_words_no_tehe for s in w], top_k=49, alpha=0.5)
    lm_linb = build_lang_matrices(non_poly["linear_b_syl"], top_k=49, alpha=0.5)

    # ------------------------------------------------------------------
    # PART 1: Artifact Falsification Check on exp05 Borderline Signals
    # ------------------------------------------------------------------
    print("=== PART 1: ARTIFACT FALSIFICATION CHECK ON EXP05 BORDERLINE SIGNALS ===", flush=True)
    def get_prose_only(mode: str, tablet_list: List[str]) -> List[str]:
        out = []
        for c in tablet_list:
            if c == "I":
                continue
            for ln in unified[c].lines:
                if c == "C" and ln.side == "a" and ln.line_num in (6, 7, 8, 9):
                    continue
                if mode == "reduced_p52":
                    out.extend(ln.reduced_p52)
                elif mode == "decomposed":
                    out.extend(ln.decomposed_glyphs)
                elif mode == "reduced_core":
                    out.extend(ln.reduced_core)
        return out

    p52_pr_tr = get_prose_only("reduced_p52", splits["explore_tablets"])
    p52_pr_te = get_prose_only("reduced_p52", splits["holdout_tablets"])
    dec_pr_tr = get_prose_only("decomposed", splits["explore_tablets"])
    dec_pr_te = get_prose_only("decomposed", splits["holdout_tablets"])
    emp_pr_tr = apply_empirical_allograph_collapse(get_prose_only("reduced_core", splits["explore_tablets"]), emp_allo, 3)
    emp_pr_te = apply_empirical_allograph_collapse(get_prose_only("reduced_core", splits["holdout_tablets"]), emp_allo, 3)

    lig_tr_pairs, _ = extract_ligature_pairs_by_split(unified, splits["explore_tablets"], emp_allo)
    lig_te_pairs, _ = extract_ligature_pairs_by_split(unified, splits["holdout_tablets"], emp_allo)

    artifact_res = {}
    art_cases = [
        ("RR_p52_Prose_FWD -> RN_Chant", p52_pr_tr, p52_pr_te, lm_rn_chant),
        ("RR_p52_Prose_REV -> RN_Chant", p52_pr_tr[::-1], p52_pr_te[::-1], lm_rn_chant),
        ("RR_p52_Prose_FWD -> LinearB", p52_pr_tr, p52_pr_te, lm_linb),
        ("RR_dec_Prose_FWD -> RN_Chant", dec_pr_tr, dec_pr_te, lm_rn_chant),
        ("RR_emp_Prose_FWD -> RN_Chant", emp_pr_tr, emp_pr_te, lm_rn_chant),
    ]
    print(f"{'Case':<34} {'TeSG':>7} {'TeF-R':>7} {'z_SG':>6} {'z_FR':>6} {'Cons20':>7} {'PASS':>5}", flush=True)
    for cname, tr_s, te_s, lmt in art_cases:
        r = run_benchmark_case(cname, tr_s, te_s, lmt, False, n_restarts=6, n_steps=20000, lam_kl=0.8, lam_red=0.08, base_seed=42)
        artifact_res[cname] = r
        print(f"{cname:<34} {r['holdout_seq_gain']:>+7.3f} {r['holdout_fwd_minus_rev']:>+7.3f} {r['holdout_z_seq_gain']:>+6.2f} {r['holdout_z_fwd_minus_rev']:>+6.2f} {100*r['restart_consensus_top20']:6.1f}% {'PASS' if r['passes_all_gates'] else 'no':>5}", flush=True)

    # Also test RR_LigatureInternal against Linear B non-Polynesian control!
    r_lig_lb = solve_pairs_case("RR_LigatureInt -> LinearB_Greek", lig_tr_pairs, lig_te_pairs, lm_linb, n_restarts=6, n_steps=20000, lam_kl=0.8, base_seed=42)
    artifact_res["RR_LigatureInt -> LinearB_Greek"] = r_lig_lb
    print(f"{'RR_LigatureInt -> LinearB_Greek':<34} {r_lig_lb['holdout_seq_gain']:>+7.3f} {r_lig_lb['holdout_fwd_minus_rev']:>+7.3f} {r_lig_lb['holdout_z_seq_gain']:>+6.2f} {r_lig_lb['holdout_z_fwd_minus_rev']:>+6.2f} {100*r_lig_lb['restart_consensus_top20']:6.1f}% {'PASS' if r_lig_lb['passes_all_gates'] else 'no':>5}", flush=True)

    # ------------------------------------------------------------------
    # PART 2: Allographic Catalog-Noise Sweep (0% -> 75% Splitting on Pure RN CV)
    # ------------------------------------------------------------------
    print("\n=== PART 2: ALLOGRAPHIC CATALOG-NOISE BOUNDARY SWEEP (PURE OLD RAPA NUI CV) ===", flush=True)
    base_cv = [s for w in ctrl_words for s in w][:14325]
    allo_rates = [0.0, 0.15, 0.30, 0.45, 0.60, 0.75]
    allo_sweep = []
    for sr in allo_rates:
        st = make_allograph_noise_stream(base_cv, sr, seed=42)
        tr_s, te_s = st[:10604], st[10604:]
        r = run_benchmark_case(f"AlloSplit_{int(sr*100)}pct", tr_s, te_s, lm_rn_std, true_vocab_is_lang=True, n_restarts=6, n_steps=20000, lam_kl=0.8, lam_red=0.05, base_seed=42)
        # Also compute base-syllable recovery (stripping '_v2'/'_v3' so we credit mapping 'te_v2' -> 'te'!)
        top_m = r["top_mapping"][:20]
        base_acc20 = float(np.mean([m["cipher"].split("_v")[0] == m["best_syl"] for m in top_m]))
        r["split_rate"] = sr
        r["base_syl_recovery_top20"] = round(base_acc20, 4)
        allo_sweep.append(r)
        print(
            f"  Split={int(sr*100):>2}% | V_tot={len(set(tr_s)):>3} | TeSG={r['holdout_seq_gain']:>+6.3f} | "
            f"TeF-R={r['holdout_fwd_minus_rev']:>+6.3f} (z={r['holdout_z_fwd_minus_rev']:>+5.2f}) | "
            f"Cons20={100*r['restart_consensus_top20']:5.1f}% | BaseGT20={100*base_acc20:5.1f}%",
            flush=True,
        )

    # ------------------------------------------------------------------
    # PART 3: Anchored-Decipherment Phase Transition on 50% & 65% Logosyllabic RN!
    # ------------------------------------------------------------------
    print("\n=== PART 3: ANCHORED-DECIPHERMENT PHASE TRANSITION (50% & 65% LOGOSYLLABIC OLD RAPA NUI) ===", flush=True)
    l_vocab = lm_rn_std["vocab"]
    l_idx = {s: i for i, s in enumerate(l_vocab)}
    anchor_counts = [0, 3, 6, 10, 15, 20]
    anchor_curves = {}
    for logo_pct in (0.50, 0.65):
        st = make_logosyllabic_sweep_stream(ctrl_words, logo_pct, 14325, seed=42)
        tr_s, te_s = st[:10604], st[10604:]
        # Oracle-free logogram filtering? No: filter strictly to the CV core signs present in top-49
        # OR keep exact top-49 signs and pin K_anc TRUE CV signs (just like Davletshin's cross-readings!)
        c_vocab = [s for s, _ in Counter(tr_s).most_common(49)]
        cmat_tr = build_cipher_matrices(tr_s, c_vocab)
        cmat_te = build_cipher_matrices(te_s, c_vocab)
        true_cv_indices = [(i, l_idx[s]) for i, s in enumerate(c_vocab) if s in l_idx]

        curve = []
        for k_anc in anchor_counts:
            locked = dict(true_cv_indices[:k_anc])
            free_true = [(i, li) for i, li in true_cv_indices[k_anc:]]
            perms = []
            objs = []
            for r_i in range(6):
                p, sc = solve_sa_anchored(cmat_tr, lm_rn_std, locked, lam_kl=0.8, lam_red=0.05, n_steps=20000, seed=42 + r_i * 23)
                perms.append(p)
                objs.append(sc)
            best_p = perms[int(np.argmax(objs))]
            # Accuracy strictly on the UNANCHORED (free) true CV signs!
            free_acc = float(np.mean([best_p[ci] == li for ci, li in free_true])) if free_true else 1.0
            # Consensus strictly on free CV signs
            free_c_ids = [ci for ci, _ in free_true]
            cons_free = float(
                np.mean([np.mean(perms[a][free_c_ids] == perms[b][free_c_ids]) for a in range(6) for b in range(a + 1, 6)])
            ) if free_c_ids else 1.0
            te_ev = eval_mapping(best_p, cmat_te, lm_rn_std, 0.8, 0.05)
            curve.append(
                {
                    "k_anchors": k_anc,
                    "n_free_cv": len(free_true),
                    "free_cv_recovery": round(free_acc, 4),
                    "free_cv_consensus": round(cons_free, 4),
                    "holdout_fwd_minus_rev": round(te_ev["fwd_minus_rev"], 4),
                }
            )
            print(
                f"  [Unseparated] Logo={int(logo_pct*100)}% | Anchors={k_anc:>2} | FreeCV={len(free_true):>2} | "
                f"Unanchored Recovery={100*free_acc:5.1f}% | Free Consensus={100*cons_free:5.1f}% | "
                f"TeF-R={te_ev['fwd_minus_rev']:>+6.3f}",
                flush=True,
            )
        anchor_curves[f"unsep_logo_{int(logo_pct*100)}pct"] = curve

        # Part 3b: NOW SEPARATE/MASK LOGOGRAMS FIRST (Condition 1 satisfied!), keeping ONLY
        # genuine CV-to-CV transitions (breaks across LOGO_ tokens!), then sweep K_anchors!
        tr_pairs_sep = [(a, b) for a, b in zip(tr_s[:-1], tr_s[1:]) if not a.startswith("LOGO_") and not b.startswith("LOGO_")]
        te_pairs_sep = [(a, b) for a, b in zip(te_s[:-1], te_s[1:]) if not a.startswith("LOGO_") and not b.startswith("LOGO_")]
        c_sep_vocab = [s for s, _ in Counter(x for p in tr_pairs_sep for x in p).most_common(49)]
        while len(c_sep_vocab) < 49:
            c_sep_vocab.append(f"__PAD_{len(c_sep_vocab)}")
        from experiments.exp05_hybrid_logosyllabic_solver.run import build_cipher_from_pairs
        cmat_tr_s = build_cipher_from_pairs(tr_pairs_sep, c_sep_vocab)
        cmat_te_s = build_cipher_from_pairs(te_pairs_sep, c_sep_vocab)
        true_sep_indices = [(i, l_idx[s]) for i, s in enumerate(c_sep_vocab) if s in l_idx]
        curve_sep = []
        for k_anc in anchor_counts:
            locked = dict(true_sep_indices[:k_anc])
            free_true = [(i, li) for i, li in true_sep_indices[k_anc:min(30, len(true_sep_indices))]]
            perms, objs = [], []
            for r_i in range(6):
                p, sc = solve_sa_anchored(cmat_tr_s, lm_rn_std, locked, lam_kl=0.8, lam_red=0.0, n_steps=20000, seed=42 + r_i * 29)
                perms.append(p)
                objs.append(sc)
            best_p = perms[int(np.argmax(objs))]
            free_acc = float(np.mean([best_p[ci] == li for ci, li in free_true])) if free_true else 1.0
            free_c_ids = [ci for ci, _ in free_true]
            cons_free = float(
                np.mean([np.mean(perms[a][free_c_ids] == perms[b][free_c_ids]) for a in range(6) for b in range(a + 1, 6)])
            ) if free_c_ids else 1.0
            te_ev = eval_mapping(best_p, cmat_te_s, lm_rn_std, 0.8, 0.0)
            curve_sep.append(
                {
                    "k_anchors": k_anc,
                    "n_free_cv_top30": len(free_true),
                    "free_cv_recovery": round(free_acc, 4),
                    "free_cv_consensus": round(cons_free, 4),
                    "holdout_fwd_minus_rev": round(te_ev["fwd_minus_rev"], 4),
                }
            )
            print(
                f"  [Separated]   Logo={int(logo_pct*100)}% | Anchors={k_anc:>2} | FreeCV30={len(free_true):>2} | "
                f"Unanchored Recovery={100*free_acc:5.1f}% | Free Consensus={100*cons_free:5.1f}% | "
                f"TeF-R={te_ev['fwd_minus_rev']:>+6.3f}",
                flush=True,
            )
        anchor_curves[f"sep_logo_{int(logo_pct*100)}pct"] = curve_sep

    metrics = {
        "part1_artifact_falsification": artifact_res,
        "part2_allograph_noise_sweep": allo_sweep,
        "part3_anchored_phase_transition": anchor_curves,
    }
    (EXP_DIR / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    # ------------------------------------------------------------------
    # Publication 3-Panel Summary Figure
    # ------------------------------------------------------------------
    fig, axes = plt.subplots(1, 3, figsize=(18, 5.8))

    # Panel A: Artifact Check
    ax = axes[0]
    ak = list(artifact_res.keys())
    y = np.arange(len(ak))
    acols = ["#7570B3" if ("REV" in k or "LinearB" in k) else "#D95F02" for k in ak]
    ax.barh(y, [artifact_res[k]["holdout_z_fwd_minus_rev"] for k in ak], color=acols, edgecolor="black", linewidth=0.5)
    ax.axvline(2.0, color="red", linestyle="--", linewidth=1.2, label="z_FR = +2.0")
    ax.axvline(0.0, color="black", linewidth=0.8)
    ax.set_yticks(y)
    ax.set_yticklabels(ak, fontsize=8)
    ax.invert_yaxis()
    ax.set_xlabel("Blind Holdout Fwd - Rev z-score (z_FR)")
    ax.set_title("A. Artifact Check: Unsplit Prose & Mirror/Linear B Controls")
    ax.legend(fontsize=8)
    ax.grid(axis="x", alpha=0.3)

    # Panel B: Allographic Splitting Boundary
    ax = axes[1]
    xs_a = [100 * r["split_rate"] for r in allo_sweep]
    ax.plot(xs_a, [100 * r["base_syl_recovery_top20"] for r in allo_sweep], "o-", color="#1B9E77", linewidth=2.2, label="Base CV Recovery Top-20 (%)")
    ax.plot(xs_a, [100 * r["restart_consensus_top20"] for r in allo_sweep], "s--", color="#1F78B4", linewidth=2.0, label="Multi-Restart Consensus (%)")
    ax.axhline(19.3, color="#D95F02", linestyle=":", linewidth=2.0, label="Rongorongo Observed Consensus (19.3%)")
    ax.set_xlabel("Unresolved Graphic Allograph Split Rate (%)")
    ax.set_ylabel("Recovery / Consensus (%)")
    ax.set_title("B. Robustness to Unresolved Catalog Allography (Pure Old Rapa Nui CV)")
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3)

    # Panel C: Anchored-Decipherment Phase Transition (Unseparated vs Separated Logograms!)
    ax = axes[2]
    for lbl, pretty, col, mk in [
        ("sep_logo_50pct", "Logo 50% (Logograms Separated)", "#1B9E77", "o-"),
        ("sep_logo_65pct", "Logo 65% (Logograms Separated)", "#1F78B4", "s-"),
        ("unsep_logo_50pct", "Logo 50% (Unseparated Bijection)", "#D95F02", "^--"),
        ("unsep_logo_65pct", "Logo 65% (Unseparated Bijection)", "#E7298A", "x:"),
    ]:
        c = anchor_curves[lbl]
        ax.plot([x["k_anchors"] for x in c], [100 * x["free_cv_recovery"] for x in c], mk, color=col, linewidth=2.2, markersize=6, label=pretty)
    ax.set_xlabel("Verified External Phonetic Anchors (K)")
    ax.set_ylabel("Unanchored CV Recovery (%)")
    ax.set_title("C. Two-Condition Theorem: Separating Logograms + Anchors", fontsize=10.5)
    ax.legend(fontsize=7.5, loc="best")
    ax.grid(alpha=0.3)

    axes[0].set_title("A. Artifact Check: Unsplit Prose & Mirror/Linear B", fontsize=10.5)
    axes[1].set_title("B. Robustness to Catalog Allography (Pure RN CV)", fontsize=10.5)

    plt.tight_layout(w_pad=2.0)
    plt.savefig(EXP_DIR / "information_theoretic_frontier.png", dpi=160)
    plt.close()


if __name__ == "__main__":
    main()
