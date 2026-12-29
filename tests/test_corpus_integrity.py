"""Corpus and split integrity checks for the Rongorongo lab.

These tests use only the standard library. Run them with:

    python -m unittest discover -s tests -v
"""
from __future__ import annotations

import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.rongorongo_corpus import load_unified_corpus  # noqa: E402

SPLITS_PATH = ROOT / "data" / "processed" / "splits.json"
BARTHEL_TABLETS = set("ABCDEFGHIJKLMNOPQRSTUVWXYZ")


class CorpusTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.corpus = load_unified_corpus()
        cls.splits = json.loads(SPLITS_PATH.read_text(encoding="utf-8"))

    def test_all_26_barthel_tablets_load(self) -> None:
        self.assertEqual(set(self.corpus), BARTHEL_TABLETS)

    def test_transcribed_tablets_have_lines(self) -> None:
        """A-Y carry text; Z (Poike) is listed by rongorongo.top without a transcription."""
        for code, tablet in self.corpus.items():
            if code == "Z":
                self.assertEqual(len(tablet.lines), 0, "Z gained a transcription: update docs")
            else:
                self.assertGreater(len(tablet.lines), 0, code)

    def test_line_count_matches_report(self) -> None:
        self.assertEqual(sum(len(t.lines) for t in self.corpus.values()), 314)

    def test_splits_partition_the_corpus(self) -> None:
        explore = set(self.splits["explore_tablets"])
        holdout = set(self.splits["holdout_tablets"])
        self.assertEqual(explore & holdout, set(), "a tablet is in both splits")
        self.assertEqual(explore | holdout, BARTHEL_TABLETS)

    def test_parallel_clusters_are_not_split(self) -> None:
        """Parallel-text families must stay on one side to prevent leakage."""
        explore = set(self.splits["explore_tablets"])
        holdout = set(self.splits["holdout_tablets"])
        for name, cluster in self.splits["parallel_clusters_protected"].items():
            members = set(cluster) if isinstance(cluster, list) else set(cluster.get("tablets", []))
            if not members:
                members = {c for c in name.split("_")[0] if c in BARTHEL_TABLETS}
            self.assertTrue(
                members <= explore or members <= holdout,
                f"parallel cluster {name} spans both splits: {sorted(members)}",
            )

    def test_reported_holdout_fraction_is_consistent(self) -> None:
        frac = self.splits["holdout_fraction"]
        ex = self.splits["explore_decomposed_glyphs"]
        ho = self.splits["holdout_decomposed_glyphs"]
        self.assertAlmostEqual(frac, ho / (ex + ho), places=3)
        self.assertLess(self.splits["cross_split_5gram_overlap"], 0.01)


if __name__ == "__main__":
    unittest.main()
