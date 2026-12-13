"""Experiment 00 (Stage A): Complete Rongorongo & Polynesian Corpus Audit and Frozen Blind Split.

Verifies primary corpora (CEIPP XML + rongorongo.top JSON), audits all 4 Rongorongo
representations (intact, decomposed, reduced_core, reduced_p52), audits the 95-chapter
pre-1941 Old Rapa Nui corpus + CEIPP dictionary + Polynesian comparanda, computes
phonetics-free cross-tablet n-gram overlap to prevent parallel-text leakage, and freezes
the canonical tablet-level exploration/blind-holdout split BEFORE any phonetic modeling.
"""
from __future__ import annotations

import json
import pathlib
import sys
from collections import Counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from src.rongorongo_corpus import (
    load_ceipp_xml,
    load_rongorongo_top_json,
    load_unified_corpus,
    get_tablet_sequence,
)
from src.polynesian_corpora import (
    load_full_rapanui_corpus,
    load_polynesian_comparanda,
    load_non_polynesian_comparanda,
)

EXP_DIR = pathlib.Path(__file__).resolve().parent
PROC_DIR = ROOT / "data" / "processed"
PROC_DIR.mkdir(parents=True, exist_ok=True)


def compute_5gram_overlap_matrix(tablets: dict, mode: str = "reduced_core"):
    codes = sorted(tablets.keys())
    ngrams = {}
    for c in codes:
        seq = get_tablet_sequence(tablets[c], mode=mode)
        ngrams[c] = set(tuple(seq[i : i + 5]) for i in range(max(0, len(seq) - 4)))
    mat = np.zeros((len(codes), len(codes)), dtype=float)
    shared_counts = {}
    for i, c1 in enumerate(codes):
        for j, c2 in enumerate(codes):
            if i == j:
                mat[i, j] = 1.0
                continue
            inter = len(ngrams[c1] & ngrams[c2])
            denom = min(len(ngrams[c1]), len(ngrams[c2]))
            mat[i, j] = (inter / denom) if denom > 0 else 0.0
            if i < j and inter >= 5:
                shared_counts[f"{c1}-{c2}"] = {
                    "shared_5grams": inter,
                    "overlap_min": round(mat[i, j], 4),
                }
    return codes, mat, shared_counts


def main():
    config = {
        "experiment": "exp00_corpus_audit",
        "seed": 42,
        "primary_rr_source": "CEIPP XML (kohaumotu_corpus.xml) + rongorongo.top API v1 (tablet Z supplement)",
        "rapanui_source": "Parallel Rapa Nui Corpus (95 pre-1941 chapters) + CEIPP Englert-Fuentes Dictionary",
        "holdout_policy": "Tablet-level blind holdout (~28% of decomposed glyphs), keeping major parallel cluster H/P/Q intact in exploration and reserving Mamari (C), Santiago Staff (I), and minor independent tablets in blind holdout.",
    }
    (EXP_DIR / "config.json").write_text(json.dumps(config, indent=2), encoding="utf-8")

    # 1. Load both primary Rongorongo corpora and cross-check
    ceipp = load_ceipp_xml()
    rtop = load_rongorongo_top_json()
    unified = load_unified_corpus()

    print(f"Loaded CEIPP XML: {len(ceipp)} tablets")
    print(f"Loaded rongorongo.top JSON: {len(rtop)} tablets")
    print(f"Unified corpus: {len(unified)} tablets ({''.join(sorted(unified.keys()))})")

    tablet_stats = {}
    all_intact, all_decomp, all_core, all_p52 = [], [], [], []
    total_events = 0
    total_damaged = 0
    total_in_lig = 0

    for code, td in unified.items():
        seq_i = get_tablet_sequence(td, "intact")
        seq_d = get_tablet_sequence(td, "decomposed")
        seq_c = get_tablet_sequence(td, "reduced_core")
        seq_p = get_tablet_sequence(td, "reduced_p52")
        ev_n = sum(len(ln.events) for ln in td.lines)
        ev_dmg = sum(1 for ln in td.lines for e in ln.events if e.damaged)
        ev_lig = sum(1 for ln in td.lines for e in ln.events if e.in_ligature)
        total_events += ev_n
        total_damaged += ev_dmg
        total_in_lig += ev_lig

        # Cross-check against rongorongo.top if present
        rtop_d = len(get_tablet_sequence(rtop[code], "decomposed")) if code in rtop else None
        tablet_stats[code] = {
            "name": td.name,
            "source": td.source,
            "n_lines": len(td.lines),
            "n_intact_tokens": len(seq_i),
            "n_decomposed_glyphs": len(seq_d),
            "n_reduced_p52": len(seq_p),
            "unique_intact": len(set(seq_i)),
            "unique_decomposed": len(set(seq_d)),
            "unique_reduced_core": len(set(seq_c)),
            "unique_reduced_p52": len(set(seq_p)),
            "ligature_glyph_rate": round(ev_lig / max(1, ev_n), 4),
            "damaged_event_rate": round(ev_dmg / max(1, ev_n), 4),
            "rtop_decomposed_count": rtop_d,
        }
        all_intact.extend(seq_i)
        all_decomp.extend(seq_d)
        all_core.extend(seq_c)
        all_p52.extend(seq_p)

    # Coverage analysis: how many signs cover 90%, 95%, 99% of corpus?
    def coverage_curve(seq):
        c = Counter(seq)
        tot = len(seq)
        cum = 0
        out = {}
        for rank, (_, cnt) in enumerate(c.most_common(), start=1):
            cum += cnt
            for thr in (0.80, 0.90, 0.95, 0.98, 0.99):
                k = f"k_{int(thr*100)}"
                if k not in out and cum / tot >= thr:
                    out[k] = rank
        out["total_types"] = len(c)
        out["total_tokens"] = tot
        out["hapax_types"] = sum(1 for _, v in c.items() if v == 1)
        out["top20"] = c.most_common(20)
        return out

    inv_summary = {
        "intact": coverage_curve(all_intact),
        "decomposed": coverage_curve(all_decomp),
        "reduced_core": coverage_curve(all_core),
        "reduced_p52": coverage_curve(all_p52),
    }

    # 2. Cross-tablet 5-gram overlap matrix (phonetics-free)
    codes, ov_mat, shared_5g = compute_5gram_overlap_matrix(unified, mode="reduced_core")

    # 3. Freeze blind holdout split!
    # Check major parallels: H, P, Q form the Great Tradition cluster -> ALL in exploration!
    # G, K form Small Santiago/Small London parallel pair -> keep BOTH in exploration!
    # Blind holdout tablets:
    #   C (Mamari: ~1900+ glyphs, contains lunar calendar Ca6-Ca9),
    #   I (Santiago Staff: ~2300+ glyphs, contains vertical-bar triads),
    #   O (Berlin), N (Small Vienna), V (Honolulu B.3623), X (NY Birdman), Y (Paris Snuffbox)
    # Wait: let's inspect exact overlap of C, I, N, O with exploration tablets!
    holdout_tablets = ["C", "I", "N", "O", "V", "X", "Y"]
    explore_tablets = [c for c in codes if c not in holdout_tablets]

    exp_glyphs = sum(tablet_stats[c]["n_decomposed_glyphs"] for c in explore_tablets)
    hld_glyphs = sum(tablet_stats[c]["n_decomposed_glyphs"] for c in holdout_tablets)
    tot_glyphs = exp_glyphs + hld_glyphs

    # Measure cross-split 5-gram overlap to certify leakage rate
    exp_5g = set()
    for c in explore_tablets:
        seq = get_tablet_sequence(unified[c], "reduced_core")
        exp_5g.update(tuple(seq[i : i + 5]) for i in range(max(0, len(seq) - 4)))
    hld_5g = set()
    for c in holdout_tablets:
        seq = get_tablet_sequence(unified[c], "reduced_core")
        hld_5g.update(tuple(seq[i : i + 5]) for i in range(max(0, len(seq) - 4)))
    cross_5g_leak = len(exp_5g & hld_5g) / max(1, len(hld_5g))

    splits = {
        "frozen_stage": "Stage A (exp00) — BEFORE any phonetic decoding",
        "explore_tablets": explore_tablets,
        "holdout_tablets": holdout_tablets,
        "explore_decomposed_glyphs": exp_glyphs,
        "holdout_decomposed_glyphs": hld_glyphs,
        "holdout_fraction": round(hld_glyphs / max(1, tot_glyphs), 4),
        "cross_split_5gram_overlap": round(cross_5g_leak, 4),
        "parallel_clusters_protected": {
            "HPQ_GreatTradition": ["H", "P", "Q"],
            "GK_SmallSantiago": ["G", "K"],
        },
        "holdout_anchors_reserved": {
            "C_Mamari": "Lunar calendar Ca6-Ca9 + independent ritual prose",
            "I_SantiagoStaff": "Triadic/delimited structure + longest single inscription",
        },
    }
    (PROC_DIR / "splits.json").write_text(json.dumps(splits, indent=2), encoding="utf-8")

    # 4. Audit Old Rapa Nui & Polynesian comparanda
    rn_no_q = load_full_rapanui_corpus(keep_glottal=False)
    rn_with_q = load_full_rapanui_corpus(keep_glottal=True)
    poly_comp = load_polynesian_comparanda()
    non_poly = load_non_polynesian_comparanda()

    # Check presence of famous classical chants in chapters / dictionary
    all_rn_text_lower = "\n".join(ch["rapanui_text"].lower() for ch in rn_no_q["chapters"])
    chant_hits = {
        "atua_matariri": "matariri" in all_rn_text_lower or "matariri" in " ".join(rn_no_q["dict_examples"]).lower(),
        "he_timo_te_akoako": "akoako" in all_rn_text_lower or "akoako" in " ".join(rn_no_q["dict_examples"]).lower(),
        "apai": "apai" in all_rn_text_lower or "apai" in " ".join(rn_no_q["dict_examples"]).lower(),
        "nga_ara_rongorongo": "nga-ara" in all_rn_text_lower or "kohau" in all_rn_text_lower,
    }

    rn_syl_counts = Counter(rn_no_q["syllable_stream"])
    rn_word_counts = Counter(rn_no_q["words"])

    # Book breakdown
    book_summary = {
        bk: {
            "n_lines": len(lines),
            "n_words": sum(len(ln.split()) for ln in lines),
        }
        for bk, lines in sorted(rn_no_q["by_book"].items())
    }

    # Save processed JSON cache for fast deterministic downstream experiments
    processed_rr = {}
    for code, td in unified.items():
        processed_rr[code] = {
            "code": td.code,
            "name": td.name,
            "source": td.source,
            "lines": [
                {
                    "line_id": ln.line_id,
                    "side": ln.side,
                    "line_num": ln.line_num,
                    "intact": ln.intact_tokens,
                    "decomposed": ln.decomposed_glyphs,
                    "reduced_core": ln.reduced_core,
                    "reduced_p52": ln.reduced_p52,
                    "n_events": len(ln.events),
                    "n_lig_events": sum(1 for e in ln.events if e.in_ligature),
                    "n_dmg_events": sum(1 for e in ln.events if e.damaged),
                }
                for ln in td.lines
            ],
        }
    (PROC_DIR / "rongorongo_unified.json").write_text(
        json.dumps(processed_rr, indent=1), encoding="utf-8"
    )

    metrics = {
        "rongorongo_corpus": {
            "n_tablets_unified": len(unified),
            "n_tablets_ceipp": len(ceipp),
            "n_tablets_rtop": len(rtop),
            "n_lines_total": sum(len(td.lines) for td in unified.values()),
            "total_raw_events": total_events,
            "overall_ligature_glyph_rate": round(total_in_lig / max(1, total_events), 4),
            "overall_damaged_event_rate": round(total_damaged / max(1, total_events), 4),
            "inventories": {
                k: {kk: vv for kk, vv in v.items() if kk != "top20"}
                for k, v in inv_summary.items()
            },
            "top15_decomposed": inv_summary["decomposed"]["top20"][:15],
            "top15_reduced_p52": inv_summary["reduced_p52"]["top20"][:15],
            "tablet_stats": tablet_stats,
            "major_cross_tablet_5gram_overlaps": dict(
                sorted(shared_5g.items(), key=lambda x: -x[1]["shared_5grams"])[:25]
            ),
        },
        "splits": splits,
        "rapanui_corpus": {
            "n_chapters": rn_no_q["n_chapters"],
            "n_lines": rn_no_q["n_lines"],
            "n_words_clean_native": rn_no_q["n_words"],
            "n_syllables_no_glottal": rn_no_q["n_syllables"],
            "unique_cv_syllables_no_glottal": len(rn_no_q["unique_syllables"]),
            "unique_cv_syllables_with_glottal": len(rn_with_q["unique_syllables"]),
            "dictionary_headwords": len(rn_no_q["lexicon"]),
            "dictionary_example_phrases": len(rn_no_q["dict_examples"]),
            "books": book_summary,
            "chant_hits": chant_hits,
            "top20_rapanui_syllables": rn_syl_counts.most_common(20),
            "top20_rapanui_words": rn_word_counts.most_common(20),
        },
        "comparanda": {
            "polynesian": {k: {"n_syllables": len(v), "n_types": len(set(v))} for k, v in poly_comp.items()},
            "non_polynesian": {k: {"n_tokens": len(v), "n_types": len(set(v))} for k, v in non_poly.items()},
        },
    }
    (EXP_DIR / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    # 5. Publication-grade Audit Visualization
    fig, axes = plt.subplots(2, 2, figsize=(15, 11))

    # Panel A: Tablet sizes (Explore vs Frozen Blind Holdout)
    ax = axes[0, 0]
    t_sorted = sorted(codes, key=lambda c: -tablet_stats[c]["n_decomposed_glyphs"])
    vals = [tablet_stats[c]["n_decomposed_glyphs"] for c in t_sorted]
    colors = ["#D95F02" if c in holdout_tablets else "#1B9E77" for c in t_sorted]
    ax.bar(range(len(t_sorted)), vals, color=colors, edgecolor="black", linewidth=0.5)
    ax.set_xticks(range(len(t_sorted)))
    ax.set_xticklabels(t_sorted, fontsize=9)
    ax.set_ylabel("Elementary Barthel Glyphs")
    ax.set_title(
        f"A. Corpus Size by Tablet (Total = {tot_glyphs:,d} glyphs)\n"
        f"Green = Exploration ({100*(1-splits['holdout_fraction']):.1f}%) | Orange = Blind Holdout ({100*splits['holdout_fraction']:.1f}%)"
    )
    ax.grid(axis="y", alpha=0.3)

    # Panel B: Cumulative sign-inventory coverage curves across 4 representations vs Rapa Nui CV
    ax = axes[0, 1]
    for label, seq, col, ls in [
        ("Rongorongo Intact Tokens", all_intact, "#7570B3", "--"),
        ("Rongorongo Decomposed Barthel", all_decomp, "#E7298A", "-"),
        ("Rongorongo Core (3XX->2XX, 5/6XX->4XX)", all_core, "#1B9E77", "-"),
        ("Rongorongo Pozdniakov-52 Decomp.", all_p52, "#D95F02", "-"),
        ("Authentic Old Rapa Nui CV Syllables", rn_no_q["syllable_stream"], "#1F78B4", ":"),
    ]:
        cnts = np.array([v for _, v in Counter(seq).most_common()], dtype=float)
        cdf = np.cumsum(cnts) / cnts.sum()
        x = np.arange(1, len(cdf) + 1)
        ax.plot(x, cdf * 100, label=f"{label} (V={len(cnts)})", color=col, linestyle=ls, linewidth=2.0)
    ax.set_xscale("log")
    ax.axhline(95, color="gray", linestyle=":", alpha=0.7)
    ax.axvline(55, color="black", linestyle="--", alpha=0.5, label="55-sign Polynesian CV mark")
    ax.set_xlabel("Sign Rank (log scale)")
    ax.set_ylabel("Cumulative Corpus Coverage (%)")
    ax.set_title("B. Sign Inventory Coverage: Rongorongo Representations vs Old Rapa Nui CV")
    ax.legend(fontsize=8, loc="lower right")
    ax.grid(alpha=0.3)

    # Panel C: Cross-tablet 5-gram overlap heatmap (top 18 largest tablets)
    ax = axes[1, 0]
    top18 = t_sorted[:18]
    idx18 = [codes.index(c) for c in top18]
    sub_mat = ov_mat[np.ix_(idx18, idx18)]
    np.fill_diagonal(sub_mat, 0.0)
    im = ax.imshow(sub_mat, cmap="magma", vmin=0, vmax=min(0.6, max(0.15, sub_mat.max())))
    ax.set_xticks(range(len(top18)))
    ax.set_xticklabels(top18, fontsize=8)
    ax.set_yticks(range(len(top18)))
    ax.set_yticklabels(top18, fontsize=8)
    ax.set_title("C. Phonetics-Free Cross-Tablet 5-gram Overlap (Parallel Families)")
    plt.colorbar(im, ax=ax, fraction=0.046, pad=0.04, label="Overlap / min(|T1|, |T2|)")

    # Panel D: Top 20 Old Rapa Nui CV syllables vs Top 20 Rongorongo Pozdniakov-52 signs (Zipf comparison)
    ax = axes[1, 1]
    rr_p52_freq = np.array([v for _, v in Counter(all_p52).most_common(50)], dtype=float)
    rr_p52_freq /= len(all_p52)
    rn_freq = np.array([v for _, v in rn_syl_counts.most_common(50)], dtype=float)
    rn_freq /= len(rn_no_q["syllable_stream"])
    rr_dec_freq = np.array([v for _, v in Counter(all_decomp).most_common(50)], dtype=float)
    rr_dec_freq /= len(all_decomp)
    ax.plot(np.arange(1, len(rn_freq) + 1), rn_freq * 100, "o-", color="#1F78B4", markersize=4, label=f"Old Rapa Nui CV (V={len(rn_freq)})")
    ax.plot(np.arange(1, len(rr_p52_freq) + 1), rr_p52_freq * 100, "s-", color="#D95F02", markersize=4, label="Rongorongo Pozdniakov-52 (top 50)")
    ax.plot(np.arange(1, len(rr_dec_freq) + 1), rr_dec_freq * 100, "^-", color="#E7298A", markersize=4, label="Rongorongo Decomposed (top 50)")
    ax.set_xlabel("Frequency Rank")
    ax.set_ylabel("Relative Frequency (%)")
    ax.set_title("D. Rank-Frequency Distribution (Top 50 Signs vs Old Rapa Nui CV)")
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3)

    plt.tight_layout()
    plt.savefig(EXP_DIR / "corpus_audit_overview.png", dpi=160)
    plt.close()

    # Print crisp audit summary
    print("\n=== STAGE A AUDIT SUMMARY ===")
    print(f"Rongorongo Unified: {len(unified)} tablets, {metrics['rongorongo_corpus']['n_lines_total']} lines")
    print(f"  Intact tokens:        {inv_summary['intact']['total_tokens']:,d} tokens | {inv_summary['intact']['total_types']} unique | 95% cov in {inv_summary['intact'].get('k_95')} signs")
    print(f"  Decomposed Barthel:   {inv_summary['decomposed']['total_tokens']:,d} glyphs | {inv_summary['decomposed']['total_types']} unique | 95% cov in {inv_summary['decomposed'].get('k_95')} signs")
    print(f"  Reduced Core:         {inv_summary['reduced_core']['total_tokens']:,d} glyphs | {inv_summary['reduced_core']['total_types']} unique | 95% cov in {inv_summary['reduced_core'].get('k_95')} signs")
    print(f"  Reduced Pozdniakov52: {inv_summary['reduced_p52']['total_tokens']:,d} glyphs | {inv_summary['reduced_p52']['total_types']} unique | 95% cov in {inv_summary['reduced_p52'].get('k_95')} signs")
    print(f"  Ligature rate:        {100*metrics['rongorongo_corpus']['overall_ligature_glyph_rate']:.1f}% of glyph events inside ligatures")
    print(f"Frozen Split: Explore={explore_tablets} ({exp_glyphs:,d} glyphs), Blind Holdout={holdout_tablets} ({hld_glyphs:,d} glyphs, {100*splits['holdout_fraction']:.1f}%), cross-5g overlap={100*cross_5g_leak:.2f}%")
    print(f"\nOld Rapa Nui Corpus: {rn_no_q['n_chapters']} pre-1941 chapters, {rn_no_q['n_lines']:,d} lines")
    print(f"  Clean native words:   {rn_no_q['n_words']:,d} words")
    print(f"  Exact CV syllables:   {rn_no_q['n_syllables']:,d} syllables | V={len(rn_no_q['unique_syllables'])} (no glottal), V={len(rn_with_q['unique_syllables'])} (with glottal)")
    print(f"  CEIPP Dictionary:     {len(rn_no_q['lexicon']):,d} headwords | {len(rn_no_q['dict_examples']):,d} example phrases")
    print(f"  Top 10 RN syllables:  {rn_syl_counts.most_common(10)}")
    print(f"  Top 10 RN words:      {rn_word_counts.most_common(10)}")
    print(f"  Top cross-tablet 5-gram pairs: {list(metrics['rongorongo_corpus']['major_cross_tablet_5gram_overlaps'].items())[:10]}")
    print(f"  Polynesian comparanda: {metrics['comparanda']['polynesian']}")
    print(f"  Non-Polynesian comparanda: {metrics['comparanda']['non_polynesian']}")


if __name__ == "__main__":
    main()
