"""Experiment 02 (Stage C): Phonetics-Free Structural & Internal Grammar Analysis.

Four rigorous phonetics-free analyses:
  1. Automated cross-tablet parallel passage alignment (seed-and-extend local alignment
     across all 26 tablets), empirical allograph extraction from flanked substitutions
     (testing Pozdniakov's 3XX<->2XX and 6XX<->4XX rules empirically!), and cross-tablet
     ligature-boundary agreement (Cohen's kappa).
  2. Quantitative verification of Santiago Staff (I) `076` segmentation & Fischer's
     triadic `X^1 Y Z` genealogical/cosmogonic hypothesis (segment length distribution,
     positional class divergence, and cross-segment chaining vs thematic repetition).
  3. Deep dissection of Polynesian reduplication (`AA` and `ABAB`) across tablets,
     ligature boundaries, and type diversity vs authentic Old Rapa Nui CV.
  4. Unsupervised functional-particle & phrase-boundary detector calibrated on Old Rapa Nui
     (`te, he, ki, i, o, a` distributional signature + asymmetric `{ki,i,o,a} -> te` graph).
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
from src.polynesian_corpora import load_full_rapanui_corpus

EXP_DIR = pathlib.Path(__file__).resolve().parent
PROC_DIR = ROOT / "data" / "processed"


def entropy_counter(c: Counter) -> float:
    tot = sum(c.values())
    if tot == 0:
        return 0.0
    return -sum((v / tot) * math.log2(v / tot) for v in c.values())


# ---------------------------------------------------------------------------
# 1. Automated Cross-Tablet Parallel Alignment & Empirical Allograph Discovery
# ---------------------------------------------------------------------------
def sw_local_align(
    s1: List[str],
    s2: List[str],
    match_score: int = 3,
    series_score: int = 1,
    mismatch_pen: int = -2,
    gap_pen: int = -2,
) -> Tuple[int, List[Tuple[int, int]]]:
    """Banded/window Smith-Waterman alignment on two moderate windows."""
    n, m = len(s1), len(s2)
    dp = np.zeros((n + 1, m + 1), dtype=np.int32)
    tb = np.zeros((n + 1, m + 1), dtype=np.int8)  # 1=diag, 2=up, 3=left
    best_sc = 0
    best_pos = (0, 0)
    for i in range(1, n + 1):
        a = s1[i - 1]
        a_core = to_pozdniakov_core(a)
        for j in range(1, m + 1):
            b = s2[j - 1]
            if a == b:
                sc = match_score
            elif a_core == to_pozdniakov_core(b):
                sc = series_score
            else:
                sc = mismatch_pen
            v_diag = dp[i - 1, j - 1] + sc
            v_up = dp[i - 1, j] + gap_pen
            v_left = dp[i, j - 1] + gap_pen
            v = 0
            d = 0
            if v_diag > v:
                v, d = v_diag, 1
            if v_up > v:
                v, d = v_up, 2
            if v_left > v:
                v, d = v_left, 3
            dp[i, j] = v
            tb[i, j] = d
            if v > best_sc:
                best_sc = v
                best_pos = (i, j)
    # Traceback
    i, j = best_pos
    aligned = []
    while i > 0 and j > 0 and dp[i, j] > 0:
        d = tb[i, j]
        if d == 1:
            aligned.append((i - 1, j - 1))
            i -= 1
            j -= 1
        elif d == 2:
            aligned.append((i - 1, -1))
            i -= 1
        elif d == 3:
            aligned.append((-1, j - 1))
            j -= 1
        else:
            break
    aligned.reverse()
    return int(best_sc), aligned


def find_parallel_passages(unified: dict, min_score: int = 24, window_pad: int = 25):
    """Discover parallel passages across all tablet pairs using 4-gram seeds on reduced_core
    and exact Smith-Waterman alignment on decomposed Barthel glyphs!"""
    codes = sorted(unified.keys())
    seqs_dec = {c: get_tablet_sequence(unified[c], "decomposed") for c in codes}
    seqs_core = {c: get_tablet_sequence(unified[c], "reduced_core") for c in codes}
    # Track ligature link_after for every decomposed glyph to measure Cohen's kappa on parallels!
    links_dec = {}
    for c in codes:
        lks = []
        for ln in unified[c].lines:
            for e in ln.events:
                if e.base_code is not None:
                    lks.append(1 if e.link_after in (".", ":", ";", "+") else 0)
        links_dec[c] = lks

    # Index 4-grams of reduced_core for fast seed discovery
    seed_index = defaultdict(list)
    for c in codes:
        sc = seqs_core[c]
        for i in range(len(sc) - 3):
            g = (sc[i], sc[i + 1], sc[i + 2], sc[i + 3])
            # Ignore trivial homopolymers like AAAA
            if len(set(g)) >= 2:
                seed_index[g].append((c, i))

    # Group candidate pair offsets
    pair_seeds = defaultdict(list)
    for g, occs in seed_index.items():
        if len(occs) > 40:  # skip ultra-common boilerplate
            continue
        for idx1 in range(len(occs)):
            c1, p1 = occs[idx1]
            for idx2 in range(idx1 + 1, len(occs)):
                c2, p2 = occs[idx2]
                if c1 == c2:
                    continue
                if c1 > c2:
                    c1_, p1_, c2_, p2_ = c2, p2, c1, p1
                else:
                    c1_, p1_, c2_, p2_ = c1, p1, c2, p2
                pair_seeds[(c1_, c2_)].append((p1_, p2_))

    passages = []
    allograph_subs = Counter()
    allograph_context_examples = defaultdict(list)
    lig_pair_agreements = []  # (link1, link2) across exact aligned glyph pairs

    for (c1, c2), hits in sorted(pair_seeds.items()):
        # Cluster nearby diagonal seeds (p1 - p2 within ±8)
        hits.sort()
        clusters = []
        for p1, p2 in hits:
            placed = False
            for cl in clusters:
                lp1, lp2 = cl[-1]
                if abs((p1 - p2) - (lp1 - lp2)) <= 8 and abs(p1 - lp1) <= 45:
                    cl.append((p1, p2))
                    placed = True
                    break
            if not placed:
                clusters.append([(p1, p2)])

        s1_full = seqs_dec[c1]
        s2_full = seqs_dec[c2]
        lk1_full = links_dec[c1]
        lk2_full = links_dec[c2]

        used_spans = []
        for cl in clusters:
            p1_min = max(0, min(x[0] for x in cl) - window_pad)
            p1_max = min(len(s1_full), max(x[0] for x in cl) + 4 + window_pad)
            p2_min = max(0, min(x[1] for x in cl) - window_pad)
            p2_max = min(len(s2_full), max(x[1] for x in cl) + 4 + window_pad)
            if p1_max - p1_min > 320:
                # Split huge alignments cleanly in chunks of 250 or allow full up to 350
                p1_max = min(p1_max, p1_min + 320)
                p2_max = min(p2_max, p2_min + 320)

            sc, aln = sw_local_align(s1_full[p1_min:p1_max], s2_full[p2_min:p2_max])
            if sc < min_score or len(aln) < 8:
                continue
            # Convert to global indices
            g_aln = [(p1_min + i if i >= 0 else -1, p2_min + j if j >= 0 else -1) for i, j in aln]
            g1_s = min(i for i, _ in g_aln if i >= 0)
            g1_e = max(i for i, _ in g_aln if i >= 0)
            g2_s = min(j for _, j in g_aln if j >= 0)
            g2_e = max(j for _, j in g_aln if j >= 0)

            # Deduplicate overlapping alignments for same tablet pair
            dup = False
            for u1s, u1e, u2s, u2e in used_spans:
                if min(g1_e, u1e) - max(g1_s, u1s) > 4 and min(g2_e, u2e) - max(g2_s, u2s) > 4:
                    dup = True
                    break
            if dup:
                continue
            used_spans.append((g1_s, g1_e, g2_s, g2_e))

            n_exact = sum(1 for i, j in g_aln if i >= 0 and j >= 0 and s1_full[i] == s2_full[j])
            n_match_core = sum(
                1 for i, j in g_aln
                if i >= 0 and j >= 0 and to_pozdniakov_core(s1_full[i]) == to_pozdniakov_core(s2_full[j])
            )
            n_pos = sum(1 for i, j in g_aln if i >= 0 and j >= 0)
            ident = n_exact / max(1, n_pos)
            if ident < 0.45:
                continue

            passages.append(
                {
                    "pair": f"{c1}-{c2}",
                    "t1": c1,
                    "t2": c2,
                    "t1_span": [g1_s, g1_e],
                    "t2_span": [g2_s, g2_e],
                    "score": sc,
                    "length": len(g_aln),
                    "exact_identity": round(ident, 4),
                    "core_identity": round(n_match_core / max(1, n_pos), 4),
                }
            )

            # Extract flanked single-position allograph substitutions:
            # exact match at k-1 and k+1 (or >=2 matches in window [k-2,k-1] and [k+1,k+2])
            for k in range(1, len(g_aln) - 1):
                i, j = g_aln[k]
                if i < 0 or j < 0:
                    continue
                g1, g2 = s1_full[i], s2_full[j]
                if g1 == g2:
                    # Also record ligature-link agreement for identical aligned glyphs!
                    if i < len(lk1_full) and j < len(lk2_full):
                        lig_pair_agreements.append((lk1_full[i], lk2_full[j]))
                    continue
                # Check flanking exact matches
                li, lj = g_aln[k - 1]
                ri, rj = g_aln[k + 1]
                left_ok = li >= 0 and lj >= 0 and s1_full[li] == s2_full[lj]
                right_ok = ri >= 0 and rj >= 0 and s1_full[ri] == s2_full[rj]
                if left_ok and right_ok:
                    pair_key = tuple(sorted((g1, g2)))
                    allograph_subs[pair_key] += 1
                    if len(allograph_context_examples[pair_key]) < 3:
                        ctx = f"{c1}/{c2}: {s1_full[li]} [{g1}|{g2}] {s1_full[ri]}"
                        allograph_context_examples[pair_key].append(ctx)

    # Compute Cohen's kappa on cross-tablet ligature linkers!
    n_lig = len(lig_pair_agreements)
    if n_lig > 0:
        n11 = sum(1 for a, b in lig_pair_agreements if a == 1 and b == 1)
        n00 = sum(1 for a, b in lig_pair_agreements if a == 0 and b == 0)
        n10 = sum(1 for a, b in lig_pair_agreements if a == 1 and b == 0)
        n01 = sum(1 for a, b in lig_pair_agreements if a == 0 and b == 1)
        p_o = (n11 + n00) / n_lig
        p1_a = (n11 + n10) / n_lig
        p1_b = (n11 + n01) / n_lig
        p_e = p1_a * p1_b + (1 - p1_a) * (1 - p1_b)
        kappa = (p_o - p_e) / max(1e-9, 1 - p_e)
    else:
        p_o, kappa = 0.0, 0.0

    # Quantify how many flanked substitutions obey Pozdniakov's 3XX<->2XX or 6XX<->4XX rules!
    total_sub_events = sum(allograph_subs.values())
    n_200_300 = sum(
        cnt for (a, b), cnt in allograph_subs.items()
        if abs(int(a) - int(b)) == 100 and (200 <= min(int(a), int(b)) < 300)
    )
    n_400_600 = sum(
        cnt for (a, b), cnt in allograph_subs.items()
        if abs(int(a) - int(b)) in (100, 200) and (400 <= min(int(a), int(b)) < 600)
    )
    n_same_core = sum(
        cnt for (a, b), cnt in allograph_subs.items()
        if to_pozdniakov_core(a) == to_pozdniakov_core(b)
    )

    return {
        "n_passages": len(passages),
        "passages_top30": sorted(passages, key=lambda x: -x["score"])[:30],
        "pair_counts": dict(Counter(p["pair"] for p in passages).most_common(25)),
        "ligature_parallel_agreement": {
            "n_aligned_identical_glyphs": n_lig,
            "observed_agreement": round(p_o, 4),
            "cohens_kappa": round(kappa, 4),
        },
        "empirical_allographs": {
            "total_flanked_substitution_events": total_sub_events,
            "unique_substituted_pairs": len(allograph_subs),
            "frac_exact_200_300_rule": round(n_200_300 / max(1, total_sub_events), 4),
            "frac_exact_400_500_600_rule": round(n_400_600 / max(1, total_sub_events), 4),
            "frac_explained_by_pozdniakov_core": round(n_same_core / max(1, total_sub_events), 4),
            "top40_pairs": [
                {
                    "pair": [a, b],
                    "count": cnt,
                    "same_pozdniakov_core": to_pozdniakov_core(a) == to_pozdniakov_core(b),
                    "examples": allograph_context_examples[(a, b)],
                }
                for (a, b), cnt in allograph_subs.most_common(40)
            ],
        },
    }


# ---------------------------------------------------------------------------
# 2. Santiago Staff (Tablet I) Triad Analysis — Fischer's X^1 Y Z Hypothesis
# ---------------------------------------------------------------------------
def analyze_santiago_staff_triads(unified: dict, seed: int = 42) -> Dict[str, object]:
    """Rigorously test Fischer's (1995) X^1 Y Z triad hypothesis on Tablet I (Santiago Staff).

    Note: Tablet I is in our BLIND HOLDOUT for phonetic decoding, so this analysis is
    strictly PHONETICS-FREE structural morphology!
    """
    ti = unified["I"]
    # Both intact tokens (looking for tokens containing 076!) and decomposed glyphs
    intact_seq = get_tablet_sequence(ti, "intact")
    decomp_seq = get_tablet_sequence(ti, "decomposed")
    core_seq = get_tablet_sequence(ti, "reduced_core")

    # On Tablet I, 076 often attaches as suffix/ligature to glyph X (Fischer's X^1 = X.076)
    # OR appears as standalone 076! Let's check BOTH!
    tok_has_076 = [i for i, tok in enumerate(intact_seq) if "076" in tok.split(".")]
    tok_ends_076 = [i for i, tok in enumerate(intact_seq) if tok.split(".")[-1] == "076"]
    tok_is_076 = [i for i, tok in enumerate(intact_seq) if tok == "076"]

    # Gaps between consecutive tokens containing 076 (in intact tokens!)
    # If Fischer's X^1 Y Z holds strictly, then:
    #   position i     = X^1 (ends in 076)
    #   position i + 1 = Y
    #   position i + 2 = Z
    #   position i + 3 = X_next^1  --> step = 3 intact tokens!!
    intact_steps = [tok_has_076[k + 1] - tok_has_076[k] for k in range(len(tok_has_076) - 1)]
    step_counts_intact = Counter(intact_steps)

    # Also gaps between consecutive 076 occurrences in decomposed glyph stream
    dec_pos_076 = [i for i, g in enumerate(decomp_seq) if g == "076"]
    dec_steps = [dec_pos_076[k + 1] - dec_pos_076[k] for k in range(len(dec_pos_076) - 1)]
    step_counts_dec = Counter(dec_steps)

    # Compare intact step=3 fraction against geometric / permutation null!
    rng = random.Random(seed)
    n_tok = len(intact_seq)
    k_076 = len(tok_has_076)
    obs_step3_frac = step_counts_intact[3] / max(1, len(intact_steps))
    obs_step234_frac = (step_counts_intact[2] + step_counts_intact[3] + step_counts_intact[4]) / max(1, len(intact_steps))
    null_step3 = []
    for _ in range(500):
        pos = sorted(rng.sample(range(n_tok), k_076))
        st = [pos[j + 1] - pos[j] for j in range(len(pos) - 1)]
        null_step3.append(sum(1 for x in st if x == 3) / max(1, len(st)))
    z_step3 = (obs_step3_frac - float(np.mean(null_step3))) / (float(np.std(null_step3)) + 1e-9)

    # Extract all exact length-3 segments: [X_base, Y, Z] where intact_seq[i] ends with .076 (or contains 076)
    triads = []
    for k in range(len(tok_has_076) - 1):
        p = tok_has_076[k]
        nxt = tok_has_076[k + 1]
        if nxt - p == 3:
            # Strip 076 from X^1 to get base X
            x_parts = [g for g in intact_seq[p].split(".") if g != "076"]
            x_base = ".".join(x_parts) if x_parts else "076_ALONE"
            y_tok = intact_seq[p + 1]
            z_tok = intact_seq[p + 2]
            triads.append((x_base, y_tok, z_tok))

    # Positional slot analysis on triads (X vs Y vs Z):
    # Test 1: Are X, Y, Z drawn from distinct vocabularies? (Chi-squared / JS divergence)
    cx = Counter(t[0] for t in triads)
    cy = Counter(t[1] for t in triads)
    cz = Counter(t[2] for t in triads)

    def js_div(c1: Counter, c2: Counter) -> float:
        vocab = set(c1) | set(c2)
        n1, n2 = sum(c1.values()), sum(c2.values())
        if n1 == 0 or n2 == 0:
            return 0.0
        p = np.array([c1[v] / n1 for v in vocab])
        q = np.array([c2[v] / n2 for v in vocab])
        m = 0.5 * (p + q)
        kl_pm = np.sum(np.where(p > 0, p * np.log2(p / m), 0.0))
        kl_qm = np.sum(np.where(q > 0, q * np.log2(q / m), 0.0))
        return float(0.5 * (kl_pm + kl_qm))

    js_xy = js_div(cx, cy)
    js_yz = js_div(cy, cz)
    js_xz = js_div(cx, cz)

    # Permutation null for JS divergence between slots
    null_js = []
    all_slot_toks = [x for t in triads for x in t]
    for _ in range(200):
        rng.shuffle(all_slot_toks)
        t1 = Counter(all_slot_toks[0::3])
        t2 = Counter(all_slot_toks[1::3])
        null_js.append(js_div(t1, t2))
    js_null_mu = float(np.mean(null_js))
    js_null_sd = float(np.std(null_js)) + 1e-9

    # Test 2: Chaining vs Thematic repetition across consecutive triads!
    # Genealogical chaining: Z_n == X_{n+1} ("A begat B; B begat C")
    # Thematic repetition:   X_n == X_{n+1} ("Atua Matariri X Y; Atua Matariri X' Y'")
    chain_z_to_x = 0
    repeat_x_to_x = 0
    repeat_y_to_y = 0
    repeat_z_to_z = 0
    adj_pairs = 0
    for k in range(len(tok_has_076) - 2):
        p0, p1, p2 = tok_has_076[k], tok_has_076[k + 1], tok_has_076[k + 2]
        if p1 - p0 == 3 and p2 - p1 == 3:
            adj_pairs += 1
            x0 = ".".join(g for g in intact_seq[p0].split(".") if g != "076") or "076"
            y0, z0 = intact_seq[p0 + 1], intact_seq[p0 + 2]
            x1 = ".".join(g for g in intact_seq[p1].split(".") if g != "076") or "076"
            y1, z1 = intact_seq[p1 + 1], intact_seq[p1 + 2]
            if z0 == x1:
                chain_z_to_x += 1
            if x0 == x1:
                repeat_x_to_x += 1
            if y0 == y1:
                repeat_y_to_y += 1
            if z0 == z1:
                repeat_z_to_z += 1

    # Also check how many 076 occurrences happen on OTHER tablets vs Tablet I
    other_076 = {
        c: get_tablet_sequence(td, "decomposed").count("076")
        for c, td in unified.items()
        if get_tablet_sequence(td, "decomposed").count("076") > 0
    }

    return {
        "tablet_I_intact_tokens": n_tok,
        "tablet_I_decomposed_glyphs": len(decomp_seq),
        "n_tokens_containing_076": k_076,
        "n_tokens_ending_in_076": len(tok_ends_076),
        "n_tokens_standalone_076": len(tok_is_076),
        "intact_step_distribution_top10": step_counts_intact.most_common(10),
        "decomposed_step_distribution_top10": step_counts_dec.most_common(10),
        "step_3_fraction_intact": round(obs_step3_frac, 4),
        "step_3_null_mean": round(float(np.mean(null_step3)), 4),
        "step_3_z_score": round(z_step3, 2),
        "step_234_fraction_intact": round(obs_step234_frac, 4),
        "n_exact_triads": len(triads),
        "slot_entropies": {
            "H_X": round(entropy_counter(cx), 3),
            "H_Y": round(entropy_counter(cy), 3),
            "H_Z": round(entropy_counter(cz), 3),
            "V_X": len(cx),
            "V_Y": len(cy),
            "V_Z": len(cz),
        },
        "slot_js_divergence": {
            "JS_XY": round(js_xy, 4),
            "JS_YZ": round(js_yz, 4),
            "JS_XZ": round(js_xz, 4),
            "JS_null_mean": round(js_null_mu, 4),
            "z_XY": round((js_xy - js_null_mu) / js_null_sd, 2),
            "z_YZ": round((js_yz - js_null_mu) / js_null_sd, 2),
            "z_XZ": round((js_xz - js_null_mu) / js_null_sd, 2),
        },
        "adjacent_triad_dynamics": {
            "n_adjacent_triad_pairs": adj_pairs,
            "genealogical_chain_Z_eq_Xnext": chain_z_to_x,
            "thematic_repeat_X_eq_Xnext": repeat_x_to_x,
            "repeat_Y_eq_Ynext": repeat_y_to_y,
            "repeat_Z_eq_Znext": repeat_z_to_z,
        },
        "top10_X_slots": cx.most_common(10),
        "top10_Y_slots": cy.most_common(10),
        "top10_Z_slots": cz.most_common(10),
        "sign_076_by_tablet": dict(sorted(other_076.items(), key=lambda x: -x[1])[:12]),
    }


# ---------------------------------------------------------------------------
# 3. Polynesian Reduplication (AA & ABAB) Deep Dissection
# ---------------------------------------------------------------------------
def analyze_reduplication(unified: dict, rn_corpus: dict) -> Dict[str, object]:
    """Compare ABAB and AA patterns across Rongorongo tablets vs authentic Old Rapa Nui CV."""
    # Rongorongo per-tablet ABAB and AA on reduced_core & decomposed
    per_tablet = {}
    all_abab_types = Counter()
    all_aa_types = Counter()
    abab_lig_internal = 0
    abab_total = 0

    for code, td in sorted(unified.items()):
        seq = get_tablet_sequence(td, "reduced_core")
        if len(seq) < 50:
            continue
        n = len(seq)
        aa = sum(1 for i in range(n - 1) if seq[i] == seq[i + 1])
        abab_hits = [
            (seq[i], seq[i + 1])
            for i in range(n - 3)
            if seq[i] == seq[i + 2] and seq[i + 1] == seq[i + 3] and seq[i] != seq[i + 1]
        ]
        for pair in abab_hits:
            all_abab_types[pair] += 1
        for i in range(n - 1):
            if seq[i] == seq[i + 1]:
                all_aa_types[seq[i]] += 1
        per_tablet[code] = {
            "N": n,
            "aa_rate": round(aa / max(1, n - 1), 5),
            "abab_count": len(abab_hits),
            "abab_rate": round(len(abab_hits) / max(1, n - 3), 5),
            "abab_unique_types": len(set(abab_hits)),
        }
        abab_total += len(abab_hits)

    # Check ABAB in authentic Old Rapa Nui CV: distinguish WORD-INTERNAL lexical reduplication
    # (like ro-go-ro-go, ma-ta-ma-ta, ko-ro-ko-ro) vs CROSS-WORD accidental/syntactic ABAB!
    rn_syls = rn_corpus["syllable_stream"]
    rn_words_syl = rn_corpus["words_syl"]
    rn_abab_all = Counter()
    for i in range(len(rn_syls) - 3):
        if rn_syls[i] == rn_syls[i + 2] and rn_syls[i + 1] == rn_syls[i + 3] and rn_syls[i] != rn_syls[i + 1]:
            rn_abab_all[(rn_syls[i], rn_syls[i + 1])] += 1

    rn_abab_word_internal = Counter()
    for w in rn_words_syl:
        for i in range(len(w) - 3):
            if w[i] == w[i + 2] and w[i + 1] == w[i + 3] and w[i] != w[i + 1]:
                rn_abab_word_internal[(w[i], w[i + 1])] += 1

    tot_rn_abab = sum(rn_abab_all.values())
    tot_rn_internal = sum(rn_abab_word_internal.values())

    # Check how often ABAB in Rongorongo is part of LONGER repeating runs (ABABAB = periodic motif
    # rather than lexical 2x reduplication!) vs strict 2x reduplication (non-periodic ABAB!)
    def strict_2x_vs_periodic(seq: List[str]) -> Dict[str, float]:
        strict = 0
        periodic = 0
        for i in range(len(seq) - 3):
            if seq[i] == seq[i + 2] and seq[i + 1] == seq[i + 3] and seq[i] != seq[i + 1]:
                # Check if preceded by AB or followed by AB (i.e., part of >=3x periodic loop!)
                prev_ab = i >= 2 and seq[i - 2] == seq[i] and seq[i - 1] == seq[i + 1]
                next_ab = i + 5 < len(seq) and seq[i + 4] == seq[i] and seq[i + 5] == seq[i + 1]
                if prev_ab or next_ab:
                    periodic += 1
                else:
                    strict += 1
        tot = strict + periodic
        return {
            "strict_2x_count": strict,
            "periodic_3x_plus_count": periodic,
            "strict_2x_rate": round(strict / max(1, len(seq) - 3), 5),
            "periodic_fraction": round(periodic / max(1, tot), 4),
        }

    rr_core_all = [x for c in sorted(unified) for x in get_tablet_sequence(unified[c], "reduced_core")]
    rr_period = strict_2x_vs_periodic(rr_core_all)
    rn_period = strict_2x_vs_periodic(rn_syls)

    return {
        "rongorongo_abab_total": abab_total,
        "rongorongo_abab_unique_types": len(all_abab_types),
        "rongorongo_abab_type_token_ratio": round(len(all_abab_types) / max(1, abab_total), 4),
        "rongorongo_strict_vs_periodic": rr_period,
        "rapanui_cv_strict_vs_periodic": rn_period,
        "rapanui_abab_rate": round(tot_rn_abab / len(rn_syls), 5),
        "rapanui_abab_unique_types": len(rn_abab_all),
        "rapanui_abab_word_internal_fraction": round(tot_rn_internal / max(1, tot_rn_abab), 4),
        "rongorongo_top15_abab": [(f"{a}-{b}", cnt) for (a, b), cnt in all_abab_types.most_common(15)],
        "rongorongo_top15_aa": all_aa_types.most_common(15),
        "rapanui_top15_abab": [(f"{a}-{b}", cnt) for (a, b), cnt in rn_abab_all.most_common(15)],
        "rapanui_top15_word_internal_abab": [(f"{a}-{b}", cnt) for (a, b), cnt in rn_abab_word_internal.most_common(15)],
        "per_tablet_reduplication": per_tablet,
    }


# ---------------------------------------------------------------------------
# 4. Unsupervised Functional Particle & Phrase-Boundary Detector (te, he, ki, i, o, a)
# ---------------------------------------------------------------------------
def particle_signature_detector(
    tablets_seqs: Dict[str, List[str]],
    top_k: int = 35,
) -> Dict[str, object]:
    """Score every frequent sign/syllable on the 4-feature Polynesian preposed-particle profile:
      1. High frequency (rank in top_k)
      2. Low self-repetition AA_ratio = P(s|s) / P(s)  (particles strongly AVOID s-s!)
      3. High cross-tablet ubiquity (document frequency fraction)
      4. Right-branching entropy advantage: H_R - H_L (particles open diverse lexical stems!)
    AND extract the top asymmetric high-PMI directional bigrams `A -> B` among top-20 frequent
    signs (checking for the Polynesian `{ki, i, o, a} -> te` preposition-determiner funnel!).
    """
    flat = [x for seq in tablets_seqs.values() for x in seq]
    n = len(flat)
    c1 = Counter(flat)
    c2 = Counter(zip(flat[:-1], flat[1:]))
    left_ctx = defaultdict(Counter)
    right_ctx = defaultdict(Counter)
    for a, b in zip(flat[:-1], flat[1:]):
        right_ctx[a][b] += 1
        left_ctx[b][a] += 1

    # Tablet ubiquity (among tablets with >= 100 tokens)
    major_tabs = [seq for seq in tablets_seqs.values() if len(seq) >= 100]
    n_maj = max(1, len(major_tabs))

    profiles = []
    top_signs = [s for s, _ in c1.most_common(top_k)]
    for rank, s in enumerate(top_signs, start=1):
        cnt = c1[s]
        p_s = cnt / n
        aa_cnt = c2[(s, s)]
        aa_obs_over_exp = (aa_cnt / max(1, cnt)) / max(1e-9, p_s)
        hl = entropy_counter(left_ctx[s])
        hr = entropy_counter(right_ctx[s])
        doc_frac = sum(1 for t in major_tabs if s in t) / n_maj
        # Composite Polynesian preposed-particle score:
        # rewards high ubiquity, low AA (<1), and right-branching (H_R - H_L > 0)
        p_score = doc_frac * (hr - hl) - 0.5 * min(3.0, aa_obs_over_exp)
        profiles.append(
            {
                "rank": rank,
                "sign": s,
                "count": cnt,
                "freq": round(p_s, 4),
                "doc_frac": round(doc_frac, 3),
                "aa_over_exp": round(aa_obs_over_exp, 3),
                "H_L": round(hl, 3),
                "H_R": round(hr, 3),
                "H_R_minus_H_L": round(hr - hl, 3),
                "particle_score": round(p_score, 3),
            }
        )

    # Asymmetric directional PMI funnel among top-20 frequent signs!
    top20 = top_signs[:20]
    asym_bigrams = []
    for a in top20:
        for b in top20:
            if a == b:
                continue
            ab = c2[(a, b)]
            ba = c2[(b, a)]
            if ab < 15:
                continue
            pmi_ab = math.log2((ab * n) / max(1, c1[a] * c1[b]))
            pmi_ba = math.log2(((ba + 0.5) * n) / max(1, c1[b] * c1[a]))
            if pmi_ab > 0.5 and (pmi_ab - pmi_ba) > 0.8:
                asym_bigrams.append(
                    {
                        "pair": f"{a} -> {b}",
                        "count_fwd": ab,
                        "count_rev": ba,
                        "pmi_fwd": round(pmi_ab, 3),
                        "pmi_asym": round(pmi_ab - pmi_ba, 3),
                    }
                )
    asym_bigrams.sort(key=lambda x: -(x["pmi_fwd"] * math.log1p(x["count_fwd"])))

    return {
        "top_particle_candidates": sorted(profiles, key=lambda x: -x["particle_score"])[:15],
        "all_top_profiles": profiles,
        "top_asymmetric_funnels": asym_bigrams[:20],
    }


def main():
    config = {
        "experiment": "exp02_structural_analysis",
        "seed": 42,
        "strictly_phonetics_free": True,
    }
    (EXP_DIR / "config.json").write_text(json.dumps(config, indent=2), encoding="utf-8")

    unified = load_unified_corpus()
    splits = json.loads((PROC_DIR / "splits.json").read_text(encoding="utf-8"))
    rn = load_full_rapanui_corpus(keep_glottal=False)

    print("1. Running automated cross-tablet parallel passage alignment...")
    par_res = find_parallel_passages(unified, min_score=24)
    print(f"   Found {par_res['n_passages']} parallel passages! Top tablet pairs: {list(par_res['pair_counts'].items())[:10]}")
    print(f"   Parallel ligature Cohen's kappa = {par_res['ligature_parallel_agreement']['cohens_kappa']:.4f} "
          f"(obs={par_res['ligature_parallel_agreement']['observed_agreement']:.4f}, N={par_res['ligature_parallel_agreement']['n_aligned_identical_glyphs']})")
    ea = par_res["empirical_allographs"]
    print(f"   Empirical flanked allograph substitutions: {ea['total_flanked_substitution_events']} events ({ea['unique_substituted_pairs']} pairs)")
    print(f"     Explained by 200<->300 rule: {100*ea['frac_exact_200_300_rule']:.1f}% | "
          f"400/500/600 rule: {100*ea['frac_exact_400_500_600_rule']:.1f}% | "
          f"All Pozdniakov core rules: {100*ea['frac_explained_by_pozdniakov_core']:.1f}%")
    print("   Top 12 empirical allograph pairs:")
    for item in ea["top40_pairs"][:12]:
        print(f"     {item['pair'][0]} <-> {item['pair'][1]} (n={item['count']}, same_core={item['same_pozdniakov_core']}) ex: {item['examples'][0]}")

    # Save empirical allographs for downstream Stage E!
    (PROC_DIR / "empirical_allographs.json").write_text(json.dumps(ea, indent=2), encoding="utf-8")

    print("\n2. Analyzing Santiago Staff (I) `076` segmentation & Fischer's X^1 Y Z triads...")
    staff_res = analyze_santiago_staff_triads(unified, seed=42)
    print(f"   Tablet I: {staff_res['tablet_I_intact_tokens']} intact tokens, {staff_res['n_tokens_containing_076']} tokens containing 076 ({staff_res['n_tokens_ending_in_076']} ending in 076)")
    print(f"   Top inter-076 step lengths (intact tokens): {staff_res['intact_step_distribution_top10'][:8]}")
    print(f"   Step=3 (exact X^1 Y Z triad) fraction = {100*staff_res['step_3_fraction_intact']:.1f}% "
          f"(null={100*staff_res['step_3_null_mean']:.1f}%, z = +{staff_res['step_3_z_score']:.2f}!)")
    print(f"   Slot JS divergence: XY={staff_res['slot_js_divergence']['JS_XY']} (z={staff_res['slot_js_divergence']['z_XY']}), "
          f"YZ={staff_res['slot_js_divergence']['JS_YZ']} (z={staff_res['slot_js_divergence']['z_YZ']}), "
          f"XZ={staff_res['slot_js_divergence']['JS_XZ']} (z={staff_res['slot_js_divergence']['z_XZ']})")
    print(f"   Adjacent triad dynamics (N={staff_res['adjacent_triad_dynamics']['n_adjacent_triad_pairs']}): "
          f"Chain Z==X_next: {staff_res['adjacent_triad_dynamics']['genealogical_chain_Z_eq_Xnext']} | "
          f"Repeat X==X_next: {staff_res['adjacent_triad_dynamics']['thematic_repeat_X_eq_Xnext']} | "
          f"Y==Y_next: {staff_res['adjacent_triad_dynamics']['repeat_Y_eq_Ynext']} | "
          f"Z==Z_next: {staff_res['adjacent_triad_dynamics']['repeat_Z_eq_Znext']}")

    print("\n3. Dissecting Polynesian reduplication (AA & ABAB) across Rongorongo vs Old Rapa Nui CV...")
    red_res = analyze_reduplication(unified, rn)
    print(f"   RR ABAB: total={red_res['rongorongo_abab_total']}, unique_types={red_res['rongorongo_abab_unique_types']} "
          f"(TTR={red_res['rongorongo_abab_type_token_ratio']}), strict-2x={red_res['rongorongo_strict_vs_periodic']['strict_2x_count']} "
          f"vs periodic(3x+)={red_res['rongorongo_strict_vs_periodic']['periodic_3x_plus_count']} ({100*red_res['rongorongo_strict_vs_periodic']['periodic_fraction']:.1f}% periodic!)")
    print(f"   RN CV ABAB: rate={red_res['rapanui_abab_rate']}, unique_types={red_res['rapanui_abab_unique_types']}, "
          f"word-internal={100*red_res['rapanui_abab_word_internal_fraction']:.1f}%, "
          f"periodic(3x+)={100*red_res['rapanui_cv_strict_vs_periodic']['periodic_fraction']:.1f}%")
    print(f"   Top 10 RR ABAB pairs: {red_res['rongorongo_top15_abab'][:10]}")
    print(f"   Top 10 RN word-internal ABAB: {red_res['rapanui_top15_word_internal_abab'][:10]}")

    print("\n4. Unsupervised functional particle & preposition->determiner funnel detection...")
    # Strictly on EXPLORATION tablets first (and separately check consistency on HOLDOUT!)
    rr_exp_seqs = {c: get_tablet_sequence(unified[c], "reduced_core") for c in splits["explore_tablets"]}
    rr_hld_seqs = {c: get_tablet_sequence(unified[c], "reduced_core") for c in splits["holdout_tablets"]}
    # Authentic Old Rapa Nui chapters
    from src.polynesian_corpora import text_to_cv_stream
    rn_ch_seqs = {}
    for ch in rn["chapters"]:
        s, _ = text_to_cv_stream(ch["rapanui_text"], keep_glottal=False)
        if len(s) >= 100:
            rn_ch_seqs[ch["slug"]] = s

    part_rn = particle_signature_detector(rn_ch_seqs, top_k=30)
    part_rr_exp = particle_signature_detector(rr_exp_seqs, top_k=35)
    part_rr_hld = particle_signature_detector(rr_hld_seqs, top_k=35)

    print("   [CALIBRATION: Old Rapa Nui CV] Top 8 detected particles:")
    for p in part_rn["top_particle_candidates"][:8]:
        print(f"     {p['sign']:<4} (rank={p['rank']:>2}, freq={p['freq']:.3f}, AA/exp={p['aa_over_exp']:.2f}, H_R-H_L={p['H_R_minus_H_L']:+.2f}, score={p['particle_score']:+.2f})")
    print("   [CALIBRATION: Old Rapa Nui CV] Top 8 asymmetric funnels (expect ki->te, i->te, o->te, a->te!):")
    for f in part_rn["top_asymmetric_funnels"][:8]:
        print(f"     {f['pair']:<10} fwd={f['count_fwd']:>4}, rev={f['count_rev']:>3}, PMI={f['pmi_fwd']:+.2f}, asym={f['pmi_asym']:+.2f}")

    print("   [RONGORONGO EXPLORE] Top 10 candidate particles:")
    for p in part_rr_exp["top_particle_candidates"][:10]:
        print(f"     {p['sign']:<4} (rank={p['rank']:>2}, freq={p['freq']:.3f}, AA/exp={p['aa_over_exp']:.2f}, H_R-H_L={p['H_R_minus_H_L']:+.2f}, score={p['particle_score']:+.2f})")
    print("   [RONGORONGO EXPLORE] Top 10 asymmetric funnels:")
    for f in part_rr_exp["top_asymmetric_funnels"][:10]:
        print(f"     {f['pair']:<12} fwd={f['count_fwd']:>4}, rev={f['count_rev']:>3}, PMI={f['pmi_fwd']:+.2f}, asym={f['pmi_asym']:+.2f}")

    metrics = {
        "parallels_and_allographs": par_res,
        "santiago_staff_triads": staff_res,
        "reduplication": red_res,
        "particles_rapanui_calibration": part_rn,
        "particles_rr_explore": part_rr_exp,
        "particles_rr_holdout": part_rr_hld,
    }
    (EXP_DIR / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    # ------------------------------------------------------------------
    # Publication 4-Panel Figure
    # ------------------------------------------------------------------
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))

    # Panel A: Empirical allograph substitutions from parallel passages
    ax = axes[0, 0]
    top_ea = ea["top40_pairs"][:15]
    labels = [f"{x['pair'][0]}↔{x['pair'][1]}" for x in top_ea]
    cnts = [x["count"] for x in top_ea]
    cols = ["#1B9E77" if x["same_pozdniakov_core"] else "#D95F02" for x in top_ea]
    y = np.arange(len(labels))
    ax.barh(y, cnts, color=cols, edgecolor="black", linewidth=0.5)
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=8.5)
    ax.invert_yaxis()
    ax.set_xlabel("Flanked Substitution Count Across Parallel Tablets")
    ax.set_title(
        f"A. Empirical Allographs from Parallel Passages (N={ea['total_flanked_substitution_events']} events)\n"
        f"Green = Matches Pozdniakov Core ({100*ea['frac_explained_by_pozdniakov_core']:.1f}%) | Orange = Novel Graphic/Lexical Pair"
    )
    ax.grid(axis="x", alpha=0.3)

    # Panel B: Santiago Staff (I) Inter-076 step distribution vs Null (Fischer Triad Test!)
    ax = axes[0, 1]
    steps = list(range(1, 11))
    s_dist = dict(staff_res["intact_step_distribution_top10"])
    # Recompute exact full step counts from 1..10
    ti = unified["I"]
    intact_seq = get_tablet_sequence(ti, "intact")
    pos076 = [i for i, tok in enumerate(intact_seq) if "076" in tok.split(".")]
    st_all = Counter(pos076[k + 1] - pos076[k] for k in range(len(pos076) - 1))
    tot_st = max(1, sum(st_all.values()))
    obs_p = [100 * st_all[s] / tot_st for s in steps]
    # Geometric null p * (1-p)^(k-1) where p = k_076 / n_tok
    p0 = len(pos076) / max(1, len(intact_seq))
    null_p = [100 * p0 * ((1 - p0) ** (s - 1)) for s in steps]
    bars = ax.bar(steps, obs_p, color=["#D95F02" if s == 3 else "#7570B3" for s in steps], edgecolor="black", linewidth=0.6, label="Observed Tablet I (Intact Tokens)")
    ax.plot(steps, null_p, "ko--", linewidth=1.8, markersize=5, label="Random Placement Null (Geometric)")
    ax.set_xticks(steps)
    ax.set_xlabel("Distance Between Consecutive `076` Markers (Intact Tokens)")
    ax.set_ylabel("Percentage of Intervals (%)")
    ax.set_title(
        f"B. Santiago Staff (I) Fischer Triad Test (`X¹ Y Z` = Step 3)\n"
        f"Step=3: {100*staff_res['step_3_fraction_intact']:.1f}% vs Null {100*staff_res['step_3_null_mean']:.1f}% (z = +{staff_res['step_3_z_score']:.1f})"
    )
    ax.legend(fontsize=8.5)
    ax.grid(axis="y", alpha=0.3)

    # Panel C: Per-Tablet ABAB Reduplication Rate vs Old Rapa Nui CV baseline
    ax = axes[1, 0]
    pt_sorted = sorted(red_res["per_tablet_reduplication"].items(), key=lambda x: -x[1]["abab_rate"])
    t_lbls = [k for k, _ in pt_sorted]
    t_rates = [100 * v["abab_rate"] for _, v in pt_sorted]
    t_cols = ["#D95F02" if k in splits["holdout_tablets"] else "#1B9E77" for k in t_lbls]
    ax.bar(range(len(t_lbls)), t_rates, color=t_cols, edgecolor="black", linewidth=0.5)
    ax.axhline(100 * red_res["rapanui_abab_rate"], color="#1F78B4", linestyle="--", linewidth=2.0, label=f"Old Rapa Nui CV ({100*red_res['rapanui_abab_rate']:.2f}%)")
    ax.set_xticks(range(len(t_lbls)))
    ax.set_xticklabels(t_lbls, fontsize=9)
    ax.set_ylabel("ABAB Reduplication Rate (% of positions)")
    ax.set_title(
        f"C. Per-Tablet ABAB Rate vs Old Rapa Nui CV\n"
        f"(RR Periodic 3x+ Loops = {100*red_res['rongorongo_strict_vs_periodic']['periodic_fraction']:.1f}% vs RN CV = {100*red_res['rapanui_cv_strict_vs_periodic']['periodic_fraction']:.1f}%)"
    )
    ax.legend(fontsize=8.5)
    ax.grid(axis="y", alpha=0.3)

    # Panel D: Unsupervised Functional Particle Fingerprint (Old Rapa Nui CV vs Rongorongo Explore)
    ax = axes[1, 1]
    for item in part_rn["all_top_profiles"][:20]:
        ax.scatter(item["aa_over_exp"], item["H_R_minus_H_L"], c="#1F78B4", marker="o", s=65, alpha=0.8)
        if item["sign"] in ("te", "he", "ki", "i", "a", "o", "ka", "na"):
            ax.annotate(f"RN:{item['sign']}", (item["aa_over_exp"], item["H_R_minus_H_L"]), textcoords="offset points", xytext=(4, 3), fontsize=8, color="#1F78B4", fontweight="bold")
    for item in part_rr_exp["all_top_profiles"][:20]:
        ax.scatter(item["aa_over_exp"], item["H_R_minus_H_L"], c="#D95F02", marker="^", s=70, alpha=0.85)
        if item["rank"] <= 10 or abs(item["H_R_minus_H_L"]) > 0.6:
            ax.annotate(f"RR:{item['sign']}", (item["aa_over_exp"], item["H_R_minus_H_L"]), textcoords="offset points", xytext=(4, -9), fontsize=8, color="#B22222")
    ax.axvline(1.0, color="gray", linestyle=":", alpha=0.6)
    ax.axhline(0.0, color="gray", linestyle=":", alpha=0.6)
    ax.set_xlabel("Immediate Self-Repetition Ratio (AA / Expected)  [Low = Particle]")
    ax.set_ylabel("Right-Branching Entropy Advantage (H_R - H_L, bits)  [High = Preposed Particle]")
    ax.set_title("D. Polynesian Particle Fingerprint: Old Rapa Nui CV (Blue) vs Rongorongo Top-20 (Orange)")
    ax.grid(alpha=0.3)

    plt.tight_layout()
    plt.savefig(EXP_DIR / "structural_analysis_overview.png", dpi=160)
    plt.close()


if __name__ == "__main__":
    main()
