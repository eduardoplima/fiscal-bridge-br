import importlib.util
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))


@unittest.skipUnless(importlib.util.find_spec("duckdb"), "needs duckdb")
class ProvisionalGapTest(unittest.TestCase):
    def setUp(self):
        import provisional_gap
        self.g = provisional_gap

    def test_annex6_changes_in_2025(self):
        p = self.g.annex6_primary
        self.assertTrue(p("revenue", "19221420", "0500", 2024))
        self.assertFalse(p("revenue", "19221420", "0500", 2025) or p("revenue", "79221420", "0500", 2025))
        self.assertFalse(p("revenue", "17115001", "0800", 2024))
        self.assertTrue(p("revenue", "17115001", "0800", 2025))

    def test_parts_add_up_to_the_gap(self):
        flows = [("revenue", "11125101", "0500", 2023, 100), ("revenue", "72150211", "0800", 2023, 30),
                 ("expenditure", "31911300", "0500", 2023, 25), ("expenditure", "45906500", "0500", 2023, 40),
                 ("expenditure", "32902200", "0500", 2023, 5)]
        # GFS side: capital increases are financial, debt charges are primary
        d = self.g.decompose(flows, lambda kind, code, source: code != "45906500")
        self.assertEqual((d["annex6"], d["gfs"]), (100 + 30 - 25 - 40, 100 - 5))
        self.assertEqual((d["intra"], d["classification"]), (-5, 40 - 5))
        self.assertEqual(d["annex6"] + d["intra"] + d["classification"], d["gfs"])
        self.assertEqual(dict(d["codes"]), {("expenditure", "45906500"): 40, ("expenditure", "32902200"): -5})

    def test_rank_correlation(self):
        a = self.g.ranks({"x": 3, "y": 2, "z": 1})
        self.assertEqual(a, {"x": 1, "y": 2, "z": 3})
        self.assertEqual(self.g.spearman(a, a), 1)
        self.assertEqual(self.g.spearman(a, {"x": 3, "y": 2, "z": 1}), -1)


if __name__ == "__main__":
    unittest.main()
