"""Experiment 05 (Stage E-2): Hybrid Logosyllabic, Article-Dropped Chant, Ligature-Internal
Word-Spell, and Information-Theoretic Detectability Boundary Investigation.

Tests the four remaining hypotheses after exp04 falsified pure/standard-prose CV encoding:
  E1. Article-Dropped / Chant-Style Old Rapa Nui (omitting `te, he` or all functional particles).
  E2. Masked-Logogram Hybrid Solver (masking high-HHI tablet-concentrated signs) &
      Ligature-Internal Word-Spell Solver (matching within-ligature RR transitions strictly
      against within-word Old Rapa Nui CV transitions!).
  E3. Solver-Free Spectral & Transition-Asymmetry Geometry (SVD effective rank + ||T - T^T||_F / ||T||_F)
      comparing Rongorongo against CV, word-internal CV, logosyllabic, word-logographic, and mnemonics.
  E4. Quantitative Detectability Boundary Sweep: Old Rapa Nui logosyllabic fraction (0% -> 90%
      logograms) to pinpoint the exact mathematical frontier where unsupervised CV recovery fails!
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

from src.rongorongo_corpus import load_unified_corpus, get_tablet_sequence, to_pozdniakov_core
from src.polynesian_corpora import (
    load_full_rapanui_corpus,
    RAPANUI_PARTICLES,
)
from experiments.exp04_cv_grid_solver.run import (
    build_lang_matrices,
    build_cipher_matrices,
    eval_mapping,
    solve_sa_single,
    run_benchmark_case,
    apply_empirical_allograph_collapse,
)

EXP_DIR = pathlib.Path(__file__).resolve().parent
PROC_DIR = ROOT / "data" / "processed"


def build_word_internal_lang_matrices(words_syl: List[List[str]], top_k: int = 49, alpha: float = 0.5):
    """Build target language PMI strictly from WITHIN-WORD Old Rapa Nui CV transitions!
    Completely independent of cross-word syntax or omitted articles (`te`, `he`)."""
    flat = [s for w in words_syl for s in w]
    c1 = Counter(flat)
    vocab = [s for s, _ in c1.most_common(top_k)]
    K = len(vocab)
    idx = {s: i for i, s in enumerate(vocab)}

    uni = np.zeros(K, dtype=np.float64)
    bi = np.zeros((K, K), dtype=np.float64)
    abab = np.zeros((K, K), dtype=np.float64)
    for w in words_syl:
        for s in w:
            if s in idx:
                uni[idx[s]] += 1.0
        for a, b in zip(w[:-1], w[1:]):
            if a in idx and b in idx:
                bi[idx[a], idx[b]] += 1.0
        for i in range(len(w) - 3):
            if w[i] == w[i + 2] and w[i + 1] == w[i + 3] and w[i] != w[i + 1]:
                if w[i] in idx and w[i + 1] in idx:
                    abab[idx[w[i]], idx[w[i + 1]]] += 1.0

    p1 = (uni + alpha) / (uni.sum() + alpha * K)
    p_cond = (bi + alpha) / (bi.sum(axis=1, keepdims=True) + alpha * K)
    pmi = np.log2(p_cond / p1[None, :])
    p_abab = (abab + 0.25) / (abab.sum() + 0.25 * K * K)
    abab_pmi = np.clip(np.log2(p_abab / np.maximum(1e-12, np.outer(p1, p1))), -4.0, 6.0)
    return {
        "vocab": vocab,
        "K": K,
        "p1": p1,
        "log_p1": np.log2(p1),
        "pmi": pmi,
        "abab_pmi": abab_pmi,
    }


def extract_ligature_pairs_by_split(unified: dict, tablet_codes: List[str], emp_allo: dict) -> Tuple[List[Tuple[str, str]], List[str]]:
    """Extract strictly WITHIN-LIGATURE adjacent glyph pairs `(a, b)` for a set of tablets."""
    pairs = []
    uni = []
    # Build collapse map
    parent = {}
    def find(x):
        while parent.get(x, x) != x:
            parent[x] = parent.get(parent[x], parent[x])
            x = parent[x]
        return x
    for item in emp_allo.get("top40_pairs", []):
        if item["count"] >= 3:
            a, b = item["pair"]
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[max(ra, rb)] = min(ra, rb)

    for c in tablet_codes:
        td = unified[c]
        for ln in td.lines:
            evs = [e for e in ln.events if e.base_code is not None]
            for i in range(len(evs) - 1):
                if evs[i].link_after in (".", ":", ";", "+"):
                    a = find(to_pozdniakov_core(evs[i].base_code))
                    b = find(to_pozdniakov_core(evs[i + 1].base_code))
                    pairs.append((a, b))
                    uni.append(a)
                    uni.append(b)
    return pairs, uni


def build_cipher_from_pairs(pairs: List[Tuple[str, str]], vocab: List[str]) -> dict:
    K = len(vocab)
    idx = {s: i for i, s in enumerate(vocab)}
    uni = np.zeros(K, dtype=np.float64)
    bi = np.zeros((K, K), dtype=np.float64)
    for a, b in pairs:
        if a in idx:
            uni[idx[a]] += 1.0
        if b in idx:
            uni[idx[b]] += 1.0
        if a in idx and b in idx:
            bi[idx[a], idx[b]] += 1.0
    q1 = uni / max(1.0, uni.sum())
    T = bi / max(1.0, bi.sum())
    return {
        "q1": q1,
        "T": T,
        "R": np.zeros((K, K), dtype=np.float64),
        "n_bi": int(bi.sum()),
        "n_abab": 0,
        "coverage": float(bi.sum() / max(1, len(pairs))),
    }


def solve_pairs_case(
    name: str,
    tr_pairs: List[Tuple[str, str]],
    te_pairs: List[Tuple[str, str]],
    lmat: dict,
    n_restarts: int = 6,
    n_steps: int = 20000,
    lam_kl: float = 0.8,
    base_seed: int = 42,
) -> Dict[str, object]:
    K = lmat["K"]
    c1 = Counter(x for p in tr_pairs for x in p)
    c_vocab = [s for s, _ in c1.most_common(K)]
    while len(c_vocab) < K:
        c_vocab.append(f"__PAD_{len(c_vocab)}")
    cmat_tr = build_cipher_from_pairs(tr_pairs, c_vocab)
    cmat_te = build_cipher_from_pairs(te_pairs, c_vocab)

    perms, objs = [], []
    for r in range(n_restarts):
        p, sc = solve_sa_single(cmat_tr, lmat, lam_kl=lam_kl, lam_red=0.0, n_steps=n_steps, seed=base_seed + r * 19)
        perms.append(p)
        objs.append(sc)
    best_p = perms[int(np.argmax(objs))]
    tr_ev = eval_mapping(best_p, cmat_tr, lmat, lam_kl, 0.0)
    te_ev = eval_mapping(best_p, cmat_te, lmat, lam_kl, 0.0)

    ag20 = [float(np.mean(perms[i][:20] == perms[j][:20])) for i in range(n_restarts) for j in range(i + 1, n_restarts)]
    rng = np.random.default_rng(base_seed + 777)
    n_sg, n_fr = [], []
    for _ in range(200):
        rp = rng.permutation(K)
        ev = eval_mapping(rp, cmat_te, lmat, lam_kl, 0.0)
        n_sg.append(ev["seq_gain_fwd"])
        n_fr.append(ev["fwd_minus_rev"])
    z_sg = (te_ev["seq_gain_fwd"] - float(np.mean(n_sg))) / (float(np.std(n_sg)) + 1e-9)
    z_fr = (te_ev["fwd_minus_rev"] - float(np.mean(n_fr))) / (float(np.std(n_fr)) + 1e-9)

    return {
        "name": name,
        "K": K,
        "test_coverage": round(cmat_te["coverage"], 4),
        "train_seq_gain": round(tr_ev["seq_gain_fwd"], 4),
        "holdout_seq_gain": round(te_ev["seq_gain_fwd"], 4),
        "holdout_fwd_minus_rev": round(te_ev["fwd_minus_rev"], 4),
        "holdout_z_seq_gain": round(z_sg, 2),
        "holdout_z_fwd_minus_rev": round(z_fr, 2),
        "restart_consensus_top20": round(float(np.mean(ag20)), 4),
        "gt_recovery_top20": None,
        "passes_all_gates": bool(
            te_ev["seq_gain_fwd"] > 0.15 and te_ev["fwd_minus_rev"] > 0.05 and z_sg >= 3.0 and z_fr >= 2.0 and float(np.mean(ag20)) >= 0.30
        ),
    }


def make_logosyllabic_sweep_stream(
    words_syl: List[List[str]],
    logo_token_fraction: float,
    total_len: int,
    seed: int = 42,
) -> List[str]:
    """Generate a synthetic Old Rapa Nui logosyllabic stream where approximately `logo_token_fraction`
    of words are replaced by dedicated word-logograms `LOGO_w`, and the rest are written in CV!"""
    rng = random.Random(seed)
    w_counts = Counter("".join(w) for w in words_syl)
    # Pick top-M words (starting from content words, expanding to particles only if fraction > 0.65)
    ranked_words = [w for w, _ in w_counts.most_common()]
    # Choose prefix of ranked words whose cumulative word count hits logo_token_fraction
    tot_w = sum(w_counts.values())
    cum = 0
    logo_set = set()
    # Prefer content words first (realistic Maya/Egyptian logosyllabary!)
    ordered = [w for w in ranked_words if w not in RAPANUI_PARTICLES] + [w for w in ranked_words if w in RAPANUI_PARTICLES]
    for w in ordered:
        if cum / tot_w >= logo_token_fraction:
            break
        logo_set.add(w)
        cum += w_counts[w]

    out = []
    idx = 0
    while len(out) < total_len:
        w = words_syl[idx % len(words_syl)]
        idx += 1
        ws = "".join(w)
        if ws in logo_set:
            out.append(f"LOGO_{ws}")
            # 20% final phonetic complement
            if rng.random() < 0.20:
                out.append(w[-1])
        else:
            out.extend(w)
    return out[:total_len]


def spectral_transition_geometry(seq: List[str], K: int = 45) -> Dict[str, float]:
    """Solver-free geometric fingerprint of the K x K transition matrix:
      - Asymmetry index: ||T - T^T||_F / ||T||_F
      - SVD Effective Rank (exponential of singular-value entropy, normalized by K)
      - Top-5 singular energy fraction (measures low-rank C x V / block factorization!)
    """
    c1 = Counter(seq)
    vocab = [s for s, _ in c1.most_common(K)]
    idx = {s: i for i, s in enumerate(vocab)}
    M = np.zeros((len(vocab), len(vocab)), dtype=np.float64)
    for a, b in zip(seq[:-1], seq[1:]):
        if a in idx and b in idx:
            M[idx[a], idx[b]] += 1.0
    if M.sum() == 0:
        return {"asymmetry": 0.0, "eff_rank_norm": 0.0, "top5_energy": 0.0}
    # Normalize by sqrt marginals (correspondence analysis / standardized PMI-like operator!)
    r = M.sum(axis=1) + 1e-9
    c = M.sum(axis=0) + 1e-9
    P = M / M.sum()
    asym = float(np.linalg.norm(P - P.T, "fro") / max(1e-12, np.linalg.norm(P, "fro")))
    # Residual matrix (P - r c^T) / sqrt(r c^T) captures pure sequential structure without rank-1 unigram!
    E = np.outer(r / M.sum(), c / M.sum())
    Z = (P - E) / np.sqrt(np.maximum(1e-12, E))
    s = np.linalg.svd(Z, compute_uv=False)
    s2 = s ** 2
    p_s = s2 / max(1e-12, s2.sum())
    h_s = -float(np.sum(np.where(p_s > 1e-12, p_s * np.log(p_s), 0.0)))
    eff_rank = math.exp(h_s) / len(vocab)
    top5 = float(s2[:5].sum() / max(1e-12, s2.sum()))
    return {
        "asymmetry": round(asym, 4),
        "eff_rank_norm": round(eff_rank, 4),
        "top5_energy": round(top5, 4),
    }


def main():
    config = {
        "experiment": "exp05_hybrid_logosyllabic_solver",
        "seed": 42,
        "n_restarts": 6,
        "n_steps": 20000,
        "polish": "exact_2opt",
    }
    (EXP_DIR / "config.json").write_text(json.dumps(config, indent=2), encoding="utf-8")

    unified = load_unified_corpus()
    splits = json.loads((PROC_DIR / "splits.json").read_text(encoding="utf-8"))
    emp_allo = json.loads((PROC_DIR / "empirical_allographs.json").read_text(encoding="utf-8"))
    exp01_m = json.loads((ROOT / "experiments" / "exp01_script_typology" / "metrics.json").read_text(encoding="utf-8"))

    rn = load_full_rapanui_corpus(keep_glottal=False)
    words_all = rn["words_syl"]
    split_w = int(len(words_all) * 0.72)
    lm_words = words_all[:split_w]
    ctrl_words = words_all[split_w:]

    # 1. Build specialized Target LMs:
    # (a) Standard Old Rapa Nui CV
    lm_rn_std = build_lang_matrices([s for w in lm_words for s in w], top_k=49, alpha=0.5)
    # (b) Article-Dropped Chant Old Rapa Nui (dropping `te`, `he`)
    lm_words_no_tehe = [w for w in lm_words if "".join(w) not in ("te", "he")]
    ctrl_words_no_tehe = [w for w in ctrl_words if "".join(w) not in ("te", "he")]
    lm_rn_chant = build_lang_matrices([s for w in lm_words_no_tehe for s in w], top_k=49, alpha=0.5)
    # (c) Pure Lexical-Stem (dropping ALL functional particles!)
    lm_words_lex = [w for w in lm_words if "".join(w) not in RAPANUI_PARTICLES]
    ctrl_words_lex = [w for w in ctrl_words if "".join(w) not in RAPANUI_PARTICLES]
    lm_rn_lex = build_lang_matrices([s for w in lm_words_lex for s in w], top_k=49, alpha=0.5)
    # (d) Strictly Within-Word Old Rapa Nui CV
    lm_rn_word_int = build_word_internal_lang_matrices(lm_words, top_k=49, alpha=0.5)

    # Rongorongo Explore & Holdout streams
    rr_core_tr = [x for c in splits["explore_tablets"] for x in get_tablet_sequence(unified[c], "reduced_core")]
    rr_core_te = [x for c in splits["holdout_tablets"] for x in get_tablet_sequence(unified[c], "reduced_core")]
    rr_emp_tr = apply_empirical_allograph_collapse(rr_core_tr, emp_allo, min_count=3)
    rr_emp_te = apply_empirical_allograph_collapse(rr_core_te, emp_allo, min_count=3)
    rr_p52_tr = [x for c in splits["explore_tablets"] for x in get_tablet_sequence(unified[c], "reduced_p52")]
    rr_p52_te = [x for c in splits["holdout_tablets"] for x in get_tablet_sequence(unified[c], "reduced_p52")]

    # High-HHI candidate logograms from exp01 (z >= 4.5) + Barthel 700-series + 076 + 041!
    high_hhi_signs = {s for s, _, _, z in exp01_m["top_concentrated_rr_core"] if z >= 4.5}
    high_hhi_signs.update({"076", "041", "070", "090"})
    def mask_logograms(seq: List[str], logo_set: set) -> List[str]:
        return [("__LOGO__" if (s in logo_set or (s.isdigit() and int(s) >= 700)) else s) for s in seq]

    # Note: `__LOGO__` is NOT in top-49 syllabogram vocab (we explicitly filter it out!)
    rr_masked_tr = [x for x in mask_logograms(rr_emp_tr, high_hhi_signs) if x != "__LOGO__"]
    # Better: keep `__LOGO__` as a break marker in sequence so transitions across a masked logogram are NOT falsely joined!
    def mask_pairs(seq: List[str], logo_set: set) -> List[Tuple[str, str]]:
        out = []
        for a, b in zip(seq[:-1], seq[1:]):
            a_logo = (a in logo_set) or (a.isdigit() and int(a) >= 700)
            b_logo = (b in logo_set) or (b.isdigit() and int(b) >= 700)
            if not a_logo and not b_logo:
                out.append((a, b))
        return out

    # Prose-only Exploration & Holdout (excluding Tablet I Staff & Mamari Ca6-Ca9 calendar lines!)
    rr_prose_tr = [x for c in splits["explore_tablets"] for x in get_tablet_sequence(unified[c], "reduced_p52")]
    rr_prose_te = []
    for c in splits["holdout_tablets"]:
        if c == "I":
            continue
        for ln in unified[c].lines:
            if c == "C" and ln.side == "a" and ln.line_num in (6, 7, 8, 9):
                continue
            rr_prose_te.extend(ln.reduced_p52)

    print("=== PART 1: HYPOTHESES E1 (ARTICLE-DROPPED CHANT) & E2 (MASKED LOGOGRAM + LIGATURE-INTERNAL) ===", flush=True)
    print(f"{'Case':<38} {'CovTe':>5} {'TrSG':>6} {'TeSG':>6} {'TeF-R':>6} {'z_SG':>6} {'z_FR':>6} {'Cons20':>6} {'GT20':>6} {'PASS':>5}", flush=True)
    print("-" * 108, flush=True)

    # Disjoint article-dropped positive controls
    pos_chant_stream = [s for w in ctrl_words_no_tehe for s in w]
    pos_lex_stream = [s for w in ctrl_words_lex for s in w]

    e12_results = {}
    seq_cases = [
        ("POS_Chant_NoTeHe -> RN_Chant", pos_chant_stream[:10600], pos_chant_stream[10600:14325], lm_rn_chant, True),
        ("POS_PureLex_NoPart -> RN_Lex", pos_lex_stream[:10600], pos_lex_stream[10600:14325], lm_rn_lex, True),
        ("RR_p52 -> RN_Chant (No te/he)", rr_p52_tr, rr_p52_te, lm_rn_chant, False),
        ("RR_emp -> RN_Chant (No te/he)", rr_emp_tr, rr_emp_te, lm_rn_chant, False),
        ("RR_p52 -> RN_Lex (No particles)", rr_p52_tr, rr_p52_te, lm_rn_lex, False),
        ("RR_p52_ProseOnly -> RN_Chant", rr_prose_tr, rr_prose_te, lm_rn_chant, False),
    ]
    for cname, tr_s, te_s, lmt, is_gt in seq_cases:
        r = run_benchmark_case(cname, tr_s, te_s, lmt, true_vocab_is_lang=is_gt, n_restarts=6, n_steps=20000, lam_kl=0.8, lam_red=0.08, base_seed=42)
        e12_results[cname] = r
        gt = f"{100*r['gt_recovery_top20']:5.1f}%" if r["gt_recovery_top20"] is not None else "   -- "
        print(f"{cname:<38} {r['test_coverage']:>5.2f} {r['train_seq_gain']:>+6.3f} {r['holdout_seq_gain']:>+6.3f} {r['holdout_fwd_minus_rev']:>+6.3f} {r['holdout_z_seq_gain']:>+6.2f} {r['holdout_z_fwd_minus_rev']:>+6.2f} {100*r['restart_consensus_top20']:5.1f}% {gt} {'PASS' if r['passes_all_gates'] else 'no':>5}", flush=True)

    # Pair-based tests: Masked Logograms & Ligature-Internal Word-Spells!
    # Also positive control for Within-Word CV pairs!
    pos_wint_tr = [(a, b) for w in ctrl_words[:int(len(ctrl_words)*0.72)] for a, b in zip(w[:-1], w[1:])]
    pos_wint_te = [(a, b) for w in ctrl_words[int(len(ctrl_words)*0.72):] for a, b in zip(w[:-1], w[1:])]

    lig_tr_pairs, _ = extract_ligature_pairs_by_split(unified, splits["explore_tablets"], emp_allo)
    lig_te_pairs, _ = extract_ligature_pairs_by_split(unified, splits["holdout_tablets"], emp_allo)
    masked_tr_pairs = mask_pairs(rr_emp_tr, high_hhi_signs)
    masked_te_pairs = mask_pairs(rr_emp_te, high_hhi_signs)

    pair_cases = [
        ("POS_WithinWord_CV -> RN_WordInt", pos_wint_tr, pos_wint_te, lm_rn_word_int),
        ("RR_LigatureInternal -> RN_WordInt", lig_tr_pairs, lig_te_pairs, lm_rn_word_int),
        ("RR_LigatureInternal -> RN_StdCV", lig_tr_pairs, lig_te_pairs, lm_rn_std),
        ("RR_MaskedLogo_Emp -> RN_Chant", masked_tr_pairs, masked_te_pairs, lm_rn_chant),
        ("RR_MaskedLogo_Emp -> RN_StdCV", masked_tr_pairs, masked_te_pairs, lm_rn_std),
    ]
    for cname, tr_p, te_p, lmt in pair_cases:
        r = solve_pairs_case(cname, tr_p, te_p, lmt, n_restarts=6, n_steps=20000, lam_kl=0.8, base_seed=42)
        e12_results[cname] = r
        print(f"{cname:<38} {r['test_coverage']:>5.2f} {r['train_seq_gain']:>+6.3f} {r['holdout_seq_gain']:>+6.3f} {r['holdout_fwd_minus_rev']:>+6.3f} {r['holdout_z_seq_gain']:>+6.2f} {r['holdout_z_fwd_minus_rev']:>+6.2f} {100*r['restart_consensus_top20']:5.1f}% {'   -- '} {'PASS' if r['passes_all_gates'] else 'no':>5}", flush=True)

    # ------------------------------------------------------------------
    # PART 2: Detectability Boundary Sweep (0% -> 90% Logogram Fraction!)
    # ------------------------------------------------------------------
    print("\n=== PART 2: INFORMATION-THEORETIC DETECTABILITY BOUNDARY SWEEP (0% -> 90% LOGOGRAMS) ===", flush=True)
    sweep_fracs = [0.0, 0.25, 0.50, 0.65, 0.75, 0.85, 0.92]
    sweep_results = []
    for lf in sweep_fracs:
        st = make_logosyllabic_sweep_stream(ctrl_words, lf, total_len=14325, seed=42)
        tr_s, te_s = st[:10604], st[10604:]
        # Oracle-free masking of LOGO_? No — measure RAW solver on top-49 signs (just like Rongorongo!)
        # AND measure GT recovery strictly on the syllabic signs present in top-49!
        r = run_benchmark_case(f"Sweep_Logo_{int(lf*100)}pct", tr_s, te_s, lm_rn_std, true_vocab_is_lang=True, n_restarts=6, n_steps=20000, lam_kl=0.8, lam_red=0.05, base_seed=42)
        # Also count how many of top-20 tokens are true CV syllables vs logograms
        n_cv_in_top20 = sum(1 for item in r["top_mapping"][:20] if not item["cipher"].startswith("LOGO_"))
        r["logo_fraction_words"] = lf
        r["cv_signs_in_top20"] = n_cv_in_top20
        sweep_results.append(r)
        print(
            f"  Logo={int(lf*100):>2}% | CV_in_top20={n_cv_in_top20:>2}/20 | "
            f"TeSG={r['holdout_seq_gain']:>+6.3f} | TeF-R={r['holdout_fwd_minus_rev']:>+6.3f} (z={r['holdout_z_fwd_minus_rev']:>+5.2f}) | "
            f"Cons20={100*r['restart_consensus_top20']:5.1f}% | GT20={100*r['gt_recovery_top20']:5.1f}% | PASS={r['passes_all_gates']}",
            flush=True,
        )

    # ------------------------------------------------------------------
    # PART 3: Solver-Free Spectral & Transition Asymmetry Geometry
    # ------------------------------------------------------------------
    print("\n=== PART 3: SOLVER-FREE TRANSITION MATRIX GEOMETRY (ASYMMETRY & SVD EFFECTIVE RANK) ===", flush=True)
    geom_corpora = {
        "RR_decomposed": [x for c in sorted(unified) for x in get_tablet_sequence(unified[c], "decomposed")],
        "RR_emp_collapsed": rr_emp_tr + rr_emp_te,
        "RR_reduced_p52": rr_p52_tr + rr_p52_te,
        "RN_Std_CV": [s for w in ctrl_words for s in w][:14325],
        "RN_Chant_NoTeHe": pos_chant_stream[:14325],
        "RN_Logo_50pct": make_logosyllabic_sweep_stream(ctrl_words, 0.50, 14325, seed=42),
        "RN_Logo_85pct": make_logosyllabic_sweep_stream(ctrl_words, 0.85, 14325, seed=42),
        "RN_Pure_Words": ["".join(w) for w in words_all][:14325],
    }
    geom_res = {}
    for gk, gseq in geom_corpora.items():
        g = spectral_transition_geometry(gseq, K=45)
        geom_res[gk] = g
        print(f"  {gk:<20} Asymmetry={g['asymmetry']:.4f} | SVD_EffRank={g['eff_rank_norm']:.4f} | Top5_Energy={g['top5_energy']:.4f}", flush=True)

    metrics = {
        "e1_e2_hybrid_results": e12_results,
        "e4_detectability_sweep": sweep_results,
        "e3_spectral_geometry": geom_res,
    }
    (EXP_DIR / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    # ------------------------------------------------------------------
    # Publication 4-Panel Figure
    # ------------------------------------------------------------------
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))

    # Panel A: E1/E2 Hybrid & Article-Dropped Results (Holdout Fwd - Rev & SeqGain)
    ax = axes[0, 0]
    ek = list(e12_results.keys())
    y = np.arange(len(ek))
    cols = ["#1B9E77" if k.startswith("POS_") else "#D95F02" for k in ek]
    ax.barh(y, [e12_results[k]["holdout_fwd_minus_rev"] for k in ek], color=cols, edgecolor="black", linewidth=0.5)
    ax.axvline(0.05, color="red", linestyle="--", linewidth=1.2, label="Pass Gate (> +0.05 bits)")
    ax.axvline(0.0, color="black", linewidth=0.8)
    ax.set_yticks(y)
    ax.set_yticklabels(ek, fontsize=8)
    ax.invert_yaxis()
    ax.set_xlabel("Blind Holdout Forward - Reverse SeqGain (bits)")
    ax.set_title("A. Article-Dropped Chant, Masked-Logogram & Ligature-Internal Tests")
    ax.legend(fontsize=8)
    ax.grid(axis="x", alpha=0.3)

    # Panel B: E1/E2 Multi-Restart Consensus
    ax = axes[0, 1]
    ax.barh(y, [100 * e12_results[k]["restart_consensus_top20"] for k in ek], color=cols, edgecolor="black", linewidth=0.5)
    ax.axvline(30.0, color="red", linestyle="--", linewidth=1.2, label="Pass Gate (≥ 30%)")
    ax.set_yticks(y)
    ax.set_yticklabels(ek, fontsize=8)
    ax.invert_yaxis()
    ax.set_xlabel("Top-20 Multi-Restart Key Consensus (%)")
    ax.set_title("B. Solver Key Convergence Across Hybrid & Chant Hypotheses")
    ax.legend(fontsize=8)
    ax.grid(axis="x", alpha=0.3)

    # Panel C: Information-Theoretic Detectability Boundary Sweep (0% -> 92% Logograms!)
    ax = axes[1, 0]
    xs = [100 * r["logo_fraction_words"] for r in sweep_results]
    gt_ys = [100 * r["gt_recovery_top20"] for r in sweep_results]
    cons_ys = [100 * r["restart_consensus_top20"] for r in sweep_results]
    fmr_ys = [r["holdout_fwd_minus_rev"] * 100 for r in sweep_results]
    ax.plot(xs, gt_ys, "o-", color="#1B9E77", linewidth=2.2, markersize=7, label="True CV Recovery Top-20 (%)")
    ax.plot(xs, cons_ys, "s--", color="#1F78B4", linewidth=2.0, markersize=6, label="Multi-Restart Consensus (%)")
    ax.axhline(19.3, color="#D95F02", linestyle=":", linewidth=2.0, label="Observed Rongorongo Best Consensus (19.3%)")
    ax.axvspan(65, 95, color="#D95F02", alpha=0.10, label="Zone Consistent with Rongorongo Null (>65–75% Non-CV)")
    ax.set_xlabel("Logogram Word-Replacement Fraction in Synthetic Old Rapa Nui (%)")
    ax.set_ylabel("Recovery / Convergence (%)")
    ax.set_title("C. Exact Detectability Frontier: Where Unsupervised CV Recovery Collapses")
    ax.legend(fontsize=8, loc="lower left")
    ax.grid(alpha=0.3)

    # Panel D: Solver-Free Transition Matrix Geometry (Asymmetry vs SVD Effective Rank)
    ax = axes[1, 1]
    for gk, g in geom_res.items():
        c = "#D95F02" if gk.startswith("RR_") else "#1F78B4"
        mk = "*" if gk.startswith("RR_") else "o"
        sz = 180 if gk.startswith("RR_") else 100
        ax.scatter(g["asymmetry"], g["eff_rank_norm"], c=c, marker=mk, s=sz, edgecolor="black", linewidth=0.6)
        ax.annotate(gk, (g["asymmetry"], g["eff_rank_norm"]), textcoords="offset points", xytext=(5, 4), fontsize=8.5)
    ax.set_xlabel("Transition Matrix Asymmetry ||P - Pᵀ||_F / ||P||_F  (Directional Phonotactics)")
    ax.set_ylabel("Normalized SVD Effective Rank of Residual Transition Matrix")
    ax.set_title("D. Solver-Free Transition Matrix Geometry: Rongorongo vs Old Rapa Nui Regimes")
    ax.grid(alpha=0.3)

    plt.tight_layout()
    plt.savefig(EXP_DIR / "hybrid_logosyllabic_and_boundary.png", dpi=160)
    plt.close()


if __name__ == "__main__":
    main()
