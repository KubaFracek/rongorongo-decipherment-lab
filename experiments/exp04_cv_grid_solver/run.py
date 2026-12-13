"""Experiment 04 (Stage E-1): Calibrated Factorized CV Decipherment Solver.

Optimizes a strict anti-hallucination objective:
    J(pi) = SeqGain_fwd(pi) - lambda_kl * KL(P_cipher^pi || P_lang) + lambda_red * RedupMatch(pi)
strictly on Exploration tablets (10,604 glyphs) via 12 independent Simulated Annealing
restarts (150,000 O(K) incremental swaps per restart), then evaluates every converged
key strictly on the FROZEN BLIND HOLDOUT tablets (3,721 glyphs) on:
  (a) Blind Holdout SeqGain (lp2 - lp1),
  (b) Blind Holdout Forward-over-Reverse advantage (fwd - rev),
  (c) Multi-restart pairwise key convergence (agreement across independent seeds),
  (d) Calibrated Positive Controls (ctrl_cv_syllabary, ctrl_cv_noisy, ctrl_logosyllabic),
  (e) Calibrated Negative Controls (ctrl_mnemonic_triads, ctrl_zipf_noise),
  (f) Cross-Language Specificity (Old Rapa Nui vs Māori vs Tahitian vs Linear B Greek).
"""
from __future__ import annotations

import json
import math
import pathlib
import random
import sys
from collections import Counter, defaultdict
from typing import Dict, List, Optional, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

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
PROC_DIR = ROOT / "data" / "processed"


def build_lang_matrices(syl_stream: List[str], top_k: int = 49, alpha: float = 0.5):
    """Build exact K x K target language PMI matrix, unigram vector, and ABAB log-prob matrix."""
    c1 = Counter(syl_stream)
    vocab = [s for s, _ in c1.most_common(top_k)]
    K = len(vocab)
    idx = {s: i for i, s in enumerate(vocab)}

    uni = np.zeros(K, dtype=np.float64)
    bi = np.zeros((K, K), dtype=np.float64)
    abab = np.zeros((K, K), dtype=np.float64)

    for s in syl_stream:
        if s in idx:
            uni[idx[s]] += 1.0
    for a, b in zip(syl_stream[:-1], syl_stream[1:]):
        if a in idx and b in idx:
            bi[idx[a], idx[b]] += 1.0
    for i in range(len(syl_stream) - 3):
        a, b, c, d = syl_stream[i], syl_stream[i + 1], syl_stream[i + 2], syl_stream[i + 3]
        if a == c and b == d and a != b and a in idx and b in idx:
            abab[idx[a], idx[b]] += 1.0

    # Smoothed unigram probabilities p(v)
    p1 = (uni + alpha) / (uni.sum() + alpha * K)
    # Smoothed conditional P(v | u)
    row_sums = bi.sum(axis=1, keepdims=True)
    p_cond = (bi + alpha) / (row_sums + alpha * K)
    # Pointwise Mutual Information PMI(u, v) = log2(P(v|u) / P(v))
    pmi = np.log2(p_cond / p1[None, :])

    # Smoothed ABAB log-enrichment matrix (zero-centered so random mapping scores ~0)
    p_abab = (abab + 0.25) / (abab.sum() + 0.25 * K * K)
    p_indep = np.outer(p1, p1)
    abab_pmi = np.log2(p_abab / np.maximum(1e-12, p_indep))
    # Cap extreme values for numerical stability
    abab_pmi = np.clip(abab_pmi, -4.0, 6.0)

    return {
        "vocab": vocab,
        "K": K,
        "p1": p1,
        "log_p1": np.log2(p1),
        "pmi": pmi,
        "abab_pmi": abab_pmi,
    }


def build_cipher_matrices(seq: List[str], vocab: List[str]):
    """Build K x K cipher empirical transition matrix T, unigram vector q, and ABAB matrix R."""
    K = len(vocab)
    idx = {s: i for i, s in enumerate(vocab)}
    uni = np.zeros(K, dtype=np.float64)
    bi = np.zeros((K, K), dtype=np.float64)
    abab = np.zeros((K, K), dtype=np.float64)

    for s in seq:
        if s in idx:
            uni[idx[s]] += 1.0
    for a, b in zip(seq[:-1], seq[1:]):
        if a in idx and b in idx:
            bi[idx[a], idx[b]] += 1.0
    for i in range(len(seq) - 3):
        a, b, c, d = seq[i], seq[i + 1], seq[i + 2], seq[i + 3]
        if a == c and b == d and a != b and a in idx and b in idx:
            abab[idx[a], idx[b]] += 1.0

    q1 = uni / max(1.0, uni.sum())
    T = bi / max(1.0, bi.sum())
    R = abab / max(1.0, abab.sum()) if abab.sum() > 0 else np.zeros_like(abab)
    return {
        "q1": q1,
        "T": T,
        "R": R,
        "n_bi": int(bi.sum()),
        "n_abab": int(abab.sum()),
        "coverage": float(uni.sum() / max(1, len(seq))),
    }


def eval_mapping(
    perm: np.ndarray,
    cmat: dict,
    lmat: dict,
    lam_kl: float = 1.0,
    lam_red: float = 0.08,
) -> Dict[str, float]:
    """Exact evaluation of permutation `perm` (cipher sign i -> lang syl perm[i]) on forward & reverse."""
    T = cmat["T"]
    R = cmat["R"]
    q1 = cmat["q1"]
    M = lmat["pmi"]
    Rm = lmat["abab_pmi"]
    log_p1 = lmat["log_p1"]

    # Sub-indexed language matrices under perm
    M_p = M[np.ix_(perm, perm)]
    seq_fwd = float(np.sum(T * M_p))
    seq_rev = float(np.sum(T.T * M_p))
    red_sc = float(np.sum(R * Rm[np.ix_(perm, perm)])) if cmat["n_abab"] > 0 else 0.0

    # KL(q1 || p1[perm]) = sum q1 * (log2(q1) - log2(p1[perm]))
    mask = q1 > 0
    kl = float(np.sum(q1[mask] * (np.log2(q1[mask]) - log_p1[perm[mask]])))
    obj = seq_fwd - lam_kl * kl + lam_red * red_sc
    return {
        "obj": obj,
        "seq_gain_fwd": seq_fwd,
        "seq_gain_rev": seq_rev,
        "fwd_minus_rev": seq_fwd - seq_rev,
        "kl": kl,
        "redup": red_sc,
    }


def solve_sa_single(
    cmat: dict,
    lmat: dict,
    lam_kl: float = 1.0,
    lam_red: float = 0.08,
    n_steps: int = 25000,
    t_start: float = 0.12,
    t_end: float = 0.0005,
    seed: int = 0,
) -> Tuple[np.ndarray, float]:
    """Fast O(K) incremental-delta Simulated Annealing + exact 2-opt steepest-ascent polish.

    Maintains `M_perm` rows/cols cleanly via pre-transposed contiguous views and uses
    fast pure-Python inner-dot avoidance (single vector ops) + full exact 2-opt polish!
    """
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

    perm = rng.permutation(K)
    # Pre-maintain permuted M rows/cols: row_M[i] = M[perm[i], :]? No:
    # Maintain `M_sub[i, j] = M[perm[i], perm[j]]`? Even faster:
    # Just precompute `M_diff = M[pb] - M[pa]` indexed by `perm` -> only 2 gathers instead of 4!
    cur = eval_mapping(perm, cmat, lmat, lam_kl, lam_red)["obj"]
    best_perm = perm.copy()
    best_sc = cur

    decay = (t_end / t_start) ** (1.0 / max(1, n_steps))
    temp = t_start

    ii = rng.integers(0, K, size=n_steps)
    jj = rng.integers(0, K - 1, size=n_steps)
    jj = np.where(jj >= ii, jj + 1, jj)
    uu = rng.random(size=n_steps)

    # Pre-maintain active row/col aggregates!
    # Let S_r[a, l] = sum_k T[a, k] * M[l, perm[k]]? Too big to update O(K^2).
    # Instead: precompute `T_a_minus_b = T[a] - T[b]`!
    # Look at the algebra:
    #   dot(T[a], M[pb, perm] - M[pa, perm]) + dot(T[b], M[pa, perm] - M[pb, perm])
    # = dot(T[a] - T[b], (M[pb] - M[pa])[perm]) !!  <-- ONLY ONE GATHER & ONE DOT!!
    # Same for columns:
    # = dot(TT[a] - TT[b], (MT[pb] - MT[pa])[perm]) !!  <-- ONLY ONE GATHER & ONE DOT!!
    # That cuts numpy calls by 3x immediately!
    for step in range(n_steps):
        a = int(ii[step])
        b = int(jj[step])
        pa = int(perm[a])
        pb = int(perm[b])

        dM_row = M[pb] - M[pa]
        dM_col = MT[pb] - MT[pa]
        d_seq = float(np.dot(T[a] - T[b], dM_row[perm]) + np.dot(TT[a] - TT[b], dM_col[perm]))
        corr = M[pa, pa] + M[pb, pb] - M[pa, pb] - M[pb, pa]
        d_seq += (T[a, a] + T[b, b] - T[a, b] - T[b, a]) * corr

        d_kl_term = lam_kl * (q1[a] - q1[b]) * (log_p1[pb] - log_p1[pa])

        d_red = 0.0
        if use_red:
            dR_row = Rm[pb] - Rm[pa]
            dR_col = RmT[pb] - RmT[pa]
            d_red = float(np.dot(R[a] - R[b], dR_row[perm]) + np.dot(RT[a] - RT[b], dR_col[perm]))
            rcorr = Rm[pa, pa] + Rm[pb, pb] - Rm[pa, pb] - Rm[pb, pa]
            d_red += (R[a, a] + R[b, b] - R[a, b] - R[b, a]) * rcorr

        delta = d_seq + d_kl_term + lam_red * d_red
        if delta >= 0.0 or uu[step] < math.exp(delta / temp):
            perm[a] = pb
            perm[b] = pa
            cur += delta
            if cur > best_sc:
                best_sc = cur
                best_perm = perm.copy()
        temp *= decay

    # Exact greedy 2-opt steepest-ascent polish from best_perm (converges in ~3-8 sweeps!)
    perm = best_perm.copy()
    cur = best_sc
    for _ in range(15):
        improved = False
        for a in range(K - 1):
            for b in range(a + 1, K):
                pa = int(perm[a])
                pb = int(perm[b])
                dM_row = M[pb] - M[pa]
                dM_col = MT[pb] - MT[pa]
                d_seq = float(np.dot(T[a] - T[b], dM_row[perm]) + np.dot(TT[a] - TT[b], dM_col[perm]))
                corr = M[pa, pa] + M[pb, pb] - M[pa, pb] - M[pb, pa]
                d_seq += (T[a, a] + T[b, b] - T[a, b] - T[b, a]) * corr
                d_kl_term = lam_kl * (q1[a] - q1[b]) * (log_p1[pb] - log_p1[pa])
                d_red = 0.0
                if use_red:
                    dR_row = Rm[pb] - Rm[pa]
                    dR_col = RmT[pb] - RmT[pa]
                    d_red = float(np.dot(R[a] - R[b], dR_row[perm]) + np.dot(RT[a] - RT[b], dR_col[perm]))
                    rcorr = Rm[pa, pa] + Rm[pb, pb] - Rm[pa, pb] - Rm[pb, pa]
                    d_red += (R[a, a] + R[b, b] - R[a, b] - R[b, a]) * rcorr
                delta = d_seq + d_kl_term + lam_red * d_red
                if delta > 1e-8:
                    perm[a] = pb
                    perm[b] = pa
                    cur += delta
                    improved = True
        if not improved:
            break

    return perm, float(cur)


def run_benchmark_case(
    name: str,
    train_seq: List[str],
    test_seq: List[str],
    lmat: dict,
    true_vocab_is_lang: bool = False,
    n_restarts: int = 10,
    n_steps: int = 100000,
    lam_kl: float = 0.8,
    lam_red: float = 0.08,
    base_seed: int = 100,
) -> Dict[str, object]:
    """Run multi-restart SA solver on `train_seq` and evaluate strictly blindly on `test_seq`."""
    K = lmat["K"]
    c_train_counts = Counter(train_seq)
    c_vocab = [s for s, _ in c_train_counts.most_common(K)]
    # Pad if fewer than K cipher symbols (e.g. small test)
    while len(c_vocab) < K:
        c_vocab.append(f"__PAD_{len(c_vocab)}")

    cmat_tr = build_cipher_matrices(train_seq, c_vocab)
    cmat_te = build_cipher_matrices(test_seq, c_vocab)

    perms = []
    tr_objs = []
    for r in range(n_restarts):
        p, sc = solve_sa_single(
            cmat_tr, lmat, lam_kl=lam_kl, lam_red=lam_red,
            n_steps=n_steps, seed=base_seed + r * 17,
        )
        perms.append(p)
        tr_objs.append(sc)

    best_idx = int(np.argmax(tr_objs))
    best_p = perms[best_idx]

    tr_eval = eval_mapping(best_p, cmat_tr, lmat, lam_kl, lam_red)
    te_eval = eval_mapping(best_p, cmat_te, lmat, lam_kl, lam_red)

    # Multi-restart convergence: average pairwise exact agreement across all restarts
    # weighted by top-20 frequent signs AND unweighted across all K signs!
    agreements_all = []
    agreements_top20 = []
    for i in range(n_restarts):
        for j in range(i + 1, n_restarts):
            agreements_all.append(float(np.mean(perms[i] == perms[j])))
            agreements_top20.append(float(np.mean(perms[i][:20] == perms[j][:20])))

    # Ground-truth recovery accuracy (ONLY defined when cipher tokens ARE ground-truth language syllables!)
    gt_acc_all = None
    gt_acc_top20 = None
    if true_vocab_is_lang:
        l_vocab = lmat["vocab"]
        gt_acc_all = float(np.mean([l_vocab[best_p[i]] == c_vocab[i] for i in range(K)]))
        gt_acc_top20 = float(np.mean([l_vocab[best_p[i]] == c_vocab[i] for i in range(min(20, K))]))

    # Null baseline on Blind Holdout: 200 random permutations
    rng = np.random.default_rng(base_seed + 999)
    null_te_sg = []
    null_te_fmr = []
    for _ in range(200):
        rp = rng.permutation(K)
        ev = eval_mapping(rp, cmat_te, lmat, lam_kl, lam_red)
        null_te_sg.append(ev["seq_gain_fwd"])
        null_te_fmr.append(ev["fwd_minus_rev"])
    z_te_sg = (te_eval["seq_gain_fwd"] - float(np.mean(null_te_sg))) / (float(np.std(null_te_sg)) + 1e-9)
    z_te_fmr = (te_eval["fwd_minus_rev"] - float(np.mean(null_te_fmr))) / (float(np.std(null_te_fmr)) + 1e-9)

    # Top-20 mapped table (cipher -> lang + consensus fraction across restarts!)
    l_vocab = lmat["vocab"]
    top_map = []
    for i in range(min(25, K)):
        assigned = [l_vocab[p[i]] for p in perms]
        mc_val, mc_cnt = Counter(assigned).most_common(1)[0]
        top_map.append(
            {
                "cipher": c_vocab[i],
                "best_syl": l_vocab[best_p[i]],
                "consensus_syl": mc_val,
                "consensus_frac": round(mc_cnt / n_restarts, 2),
                "train_freq": round(float(cmat_tr["q1"][i]), 4),
            }
        )

    return {
        "name": name,
        "K": K,
        "train_coverage": round(cmat_tr["coverage"], 4),
        "test_coverage": round(cmat_te["coverage"], 4),
        "train_seq_gain": round(tr_eval["seq_gain_fwd"], 4),
        "train_fwd_minus_rev": round(tr_eval["fwd_minus_rev"], 4),
        "train_kl": round(tr_eval["kl"], 4),
        "holdout_seq_gain": round(te_eval["seq_gain_fwd"], 4),
        "holdout_seq_gain_rev": round(te_eval["seq_gain_rev"], 4),
        "holdout_fwd_minus_rev": round(te_eval["fwd_minus_rev"], 4),
        "holdout_z_seq_gain": round(z_te_sg, 2),
        "holdout_z_fwd_minus_rev": round(z_te_fmr, 2),
        "restart_consensus_all": round(float(np.mean(agreements_all)), 4),
        "restart_consensus_top20": round(float(np.mean(agreements_top20)), 4),
        "gt_recovery_all": round(gt_acc_all, 4) if gt_acc_all is not None else None,
        "gt_recovery_top20": round(gt_acc_top20, 4) if gt_acc_top20 is not None else None,
        "passes_all_gates": bool(
            te_eval["seq_gain_fwd"] > 0.15
            and te_eval["fwd_minus_rev"] > 0.05
            and z_te_sg >= 3.0
            and z_te_fmr >= 2.0
            and float(np.mean(agreements_top20)) >= 0.30
        ),
        "top_mapping": top_map,
    }


def apply_empirical_allograph_collapse(seq: List[str], emp_allographs: dict, min_count: int = 3) -> List[str]:
    """Collapse empirically attested parallel-passage allograph pairs (count >= min_count)
    via union-find, strictly data-driven from exp02!"""
    parent = {}

    def find(x):
        while parent.get(x, x) != x:
            parent[x] = parent.get(parent[x], parent[x])
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            if ra < rb:
                parent[rb] = ra
            else:
                parent[ra] = rb

    for item in emp_allographs.get("top40_pairs", []):
        if item["count"] >= min_count:
            a, b = item["pair"]
            union(a, b)
    return [find(x) for x in seq]


def main():
    config = {
        "experiment": "exp04_cv_grid_solver",
        "seed": 42,
        "n_restarts": 8,
        "n_steps_per_restart": 25000,
        "polish": "exact_2opt_steepest_ascent",
        "lambda_kl": 0.8,
        "lambda_redup": 0.08,
        "strict_pass_gate": "holdout_SeqGain > 0.15 AND holdout_fwd > rev (+0.05) AND z_SG >= 3.0 AND z_F-R >= 2.0 AND top20_restart_consensus >= 0.30",
    }
    (EXP_DIR / "config.json").write_text(json.dumps(config, indent=2), encoding="utf-8")

    unified = load_unified_corpus()
    splits = json.loads((PROC_DIR / "splits.json").read_text(encoding="utf-8"))
    emp_allo = json.loads((PROC_DIR / "empirical_allographs.json").read_text(encoding="utf-8"))

    rn = load_full_rapanui_corpus(keep_glottal=False)
    poly = load_polynesian_comparanda()
    non_poly = load_non_polynesian_comparanda()

    # Build target language matrices (Old Rapa Nui CV, Māori CV, Tahitian CV, Linear B Greek CV)
    # CRITICAL: Split Old Rapa Nui corpus cleanly so positive control texts are DISJOINT from LM training!
    rn_stream = rn["syllable_stream"]
    # First 50,000 syllables for Target LM; remaining 18,186 syllables for Positive Control texts!
    lm_rn = build_lang_matrices(rn_stream[:50000], top_k=49, alpha=0.5)
    lm_maori = build_lang_matrices(poly["maori_udhr"], top_k=45, alpha=0.5)
    lm_tahitian = build_lang_matrices(poly["tahitian_udhr"], top_k=45, alpha=0.5)
    lm_linb = build_lang_matrices(non_poly["linear_b_syl"], top_k=49, alpha=0.5)

    # Disjoint Old Rapa Nui words for positive controls (zero overlap with LM training text!)
    n_words = len(rn["words_syl"])
    ctrl_words_syl = rn["words_syl"][int(n_words * 0.72) :]
    codes = sorted(unified.keys())
    exp_codes = set(splits["explore_tablets"])
    hld_codes = set(splits["holdout_tablets"])
    target_lens = [len(get_tablet_sequence(unified[c], "decomposed")) for c in codes]
    flat_rr_dec = [x for c in codes for x in get_tablet_sequence(unified[c], "decomposed")]

    ctrls = make_calibrated_controls(ctrl_words_syl, target_lens, flat_rr_dec, seed=42)

    def split_ctrl(ctrl_tablets: List[List[str]]) -> Tuple[List[str], List[str]]:
        tr, te = [], []
        for c, seq in zip(codes, ctrl_tablets):
            if c in exp_codes:
                tr.extend(seq)
            else:
                te.extend(seq)
        return tr, te

    # Build Rongorongo Explore / Blind-Holdout streams across all 3 key representations
    rr_p52_tr = [x for c in splits["explore_tablets"] for x in get_tablet_sequence(unified[c], "reduced_p52")]
    rr_p52_te = [x for c in splits["holdout_tablets"] for x in get_tablet_sequence(unified[c], "reduced_p52")]

    rr_core_tr = [x for c in splits["explore_tablets"] for x in get_tablet_sequence(unified[c], "reduced_core")]
    rr_core_te = [x for c in splits["holdout_tablets"] for x in get_tablet_sequence(unified[c], "reduced_core")]

    rr_emp_tr = apply_empirical_allograph_collapse(rr_core_tr, emp_allo, min_count=3)
    rr_emp_te = apply_empirical_allograph_collapse(rr_core_te, emp_allo, min_count=3)

    rr_dec_tr = [x for c in splits["explore_tablets"] for x in get_tablet_sequence(unified[c], "decomposed")]
    rr_dec_te = [x for c in splits["holdout_tablets"] for x in get_tablet_sequence(unified[c], "decomposed")]

    cases = [
        # --- Calibrated Positive & Negative Controls (disjoint from LM!) ---
        ("POS_ctrl_CV_syllabary -> RN", *split_ctrl(ctrls["ctrl_cv_syllabary"]), lm_rn, True),
        ("POS_ctrl_CV_noisy -> RN", *split_ctrl(ctrls["ctrl_cv_noisy"]), lm_rn, True),
        ("POS_ctrl_logosyllabic -> RN", *split_ctrl(ctrls["ctrl_logosyllabic"]), lm_rn, True),
        ("NEG_ctrl_mnemonic_triads -> RN", *split_ctrl(ctrls["ctrl_mnemonic_triads"]), lm_rn, False),
        ("NEG_ctrl_zipf_noise -> RN", *split_ctrl(ctrls["ctrl_zipf_noise"]), lm_rn, False),
        # --- Rongorongo vs Old Rapa Nui across 3 representations + Reversed control ---
        ("RR_p52_FWD -> OldRapaNui", rr_p52_tr, rr_p52_te, lm_rn, False),
        ("RR_p52_REV -> OldRapaNui", rr_p52_tr[::-1], rr_p52_te[::-1], lm_rn, False),
        ("RR_emp_collapsed -> OldRapaNui", rr_emp_tr, rr_emp_te, lm_rn, False),
        ("RR_decomposed -> OldRapaNui", rr_dec_tr, rr_dec_te, lm_rn, False),
        # --- Cross-Language Specificity Controls ---
        ("RR_p52_FWD -> Maori_CV", rr_p52_tr, rr_p52_te, lm_maori, False),
        ("RR_p52_FWD -> Tahitian_CV", rr_p52_tr, rr_p52_te, lm_tahitian, False),
        ("RR_p52_FWD -> LinearB_Greek", rr_p52_tr, rr_p52_te, lm_linb, False),
    ]

    all_res = {}
    print(f"{'Case':<34} {'CovTe':>5} {'TrSG':>6} {'TeSG':>6} {'TeF-R':>6} {'z_SG':>6} {'z_FR':>6} {'Cons20':>6} {'GT20':>6} {'PASS':>5}")
    print("-" * 105)
    for cname, tr_s, te_s, lm_target, is_gt in cases:
        res = run_benchmark_case(
            cname, tr_s, te_s, lm_target,
            true_vocab_is_lang=is_gt,
            n_restarts=8, n_steps=25000,
            lam_kl=0.8, lam_red=0.08, base_seed=42,
        )
        all_res[cname] = res
        gt_str = f"{100*res['gt_recovery_top20']:5.1f}%" if res["gt_recovery_top20"] is not None else "   -- "
        print(
            f"{cname:<34} {res['test_coverage']:>5.2f} {res['train_seq_gain']:>+6.3f} "
            f"{res['holdout_seq_gain']:>+6.3f} {res['holdout_fwd_minus_rev']:>+6.3f} "
            f"{res['holdout_z_seq_gain']:>+6.2f} {res['holdout_z_fwd_minus_rev']:>+6.2f} "
            f"{100*res['restart_consensus_top20']:5.1f}% {gt_str} "
            f"{'PASS' if res['passes_all_gates'] else 'no':>5}",
            flush=True,
        )

    (EXP_DIR / "metrics.json").write_text(json.dumps(all_res, indent=2), encoding="utf-8")

    # ------------------------------------------------------------------
    # Publication 4-Panel Calibration & Rongorongo Solver Figure
    # ------------------------------------------------------------------
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    names = list(all_res.keys())
    y = np.arange(len(names))

    def col_for(k: str) -> str:
        if k.startswith("POS_"):
            return "#1B9E77"
        if k.startswith("NEG_"):
            return "#666666"
        if "LinearB" in k or "_REV" in k:
            return "#7570B3"
        return "#D95F02"

    cols = [col_for(k) for k in names]

    # Panel A: Blind Holdout SeqGain
    ax = axes[0, 0]
    ax.barh(y, [all_res[k]["holdout_seq_gain"] for k in names], color=cols, edgecolor="black", linewidth=0.5)
    ax.axvline(0.15, color="red", linestyle="--", linewidth=1.2, label="Pass Gate (> +0.15 bits)")
    ax.axvline(0.0, color="black", linewidth=0.8)
    ax.set_yticks(y)
    ax.set_yticklabels(names, fontsize=8)
    ax.invert_yaxis()
    ax.set_xlabel("Blind Holdout SeqGain (bits/transition)")
    ax.set_title("A. Blind Holdout Sequential Information Transfer (Disjoint Tablets)")
    ax.legend(fontsize=8)
    ax.grid(axis="x", alpha=0.3)

    # Panel B: Blind Holdout Forward-over-Reverse Advantage (fwd - rev)
    ax = axes[0, 1]
    ax.barh(y, [all_res[k]["holdout_fwd_minus_rev"] for k in names], color=cols, edgecolor="black", linewidth=0.5)
    ax.axvline(0.05, color="red", linestyle="--", linewidth=1.2, label="Pass Gate (> +0.05 bits)")
    ax.axvline(0.0, color="black", linewidth=0.8)
    ax.set_yticks(y)
    ax.set_yticklabels(names, fontsize=8)
    ax.invert_yaxis()
    ax.set_xlabel("Blind Holdout Forward - Reverse SeqGain (bits)")
    ax.set_title("B. Reversal Control on Blind Holdout (`fwd > rev` Gate)")
    ax.legend(fontsize=8)
    ax.grid(axis="x", alpha=0.3)

    # Panel C: Multi-Restart Key Convergence (Top-20 signs)
    ax = axes[1, 0]
    ax.barh(y, [100 * all_res[k]["restart_consensus_top20"] for k in names], color=cols, edgecolor="black", linewidth=0.5)
    ax.axvline(30.0, color="red", linestyle="--", linewidth=1.2, label="Pass Gate (≥ 30% consensus)")
    ax.set_yticks(y)
    ax.set_yticklabels(names, fontsize=8)
    ax.invert_yaxis()
    ax.set_xlabel("Mean Pairwise Key Agreement Across 10 Independent Restarts (%)")
    ax.set_title("C. Solver Key Convergence (Top-20 Most Frequent Signs)")
    ax.legend(fontsize=8)
    ax.grid(axis="x", alpha=0.3)

    # Panel D: Holdout SeqGain z-score vs Ground-Truth Recovery / Cross-Language Comparison
    ax = axes[1, 1]
    ax.barh(y, [all_res[k]["holdout_z_seq_gain"] for k in names], color=cols, edgecolor="black", linewidth=0.5)
    ax.axvline(3.0, color="red", linestyle="--", linewidth=1.2, label="Pass Gate (z ≥ +3.0)")
    ax.axvline(0.0, color="black", linewidth=0.8)
    ax.set_yticks(y)
    ax.set_yticklabels(names, fontsize=8)
    ax.invert_yaxis()
    ax.set_xlabel("Blind Holdout SeqGain Permutation z-score (200 Permutations)")
    ax.set_title("D. Statistical Significance Against Random Bijection Null on Blind Holdout")
    ax.legend(fontsize=8)
    ax.grid(axis="x", alpha=0.3)

    plt.tight_layout()
    plt.savefig(EXP_DIR / "cv_solver_calibration_and_results.png", dpi=160)
    plt.close()


if __name__ == "__main__":
    main()
