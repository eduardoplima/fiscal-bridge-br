import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from map_rules import best_rule, classify, read


def rule(pattern, gfs, kind="expenditure"):
    return {"type": kind, "pattern": pattern, "gfs": gfs}


class TestRules(unittest.TestCase):
    RULES = [rule("33", "2"), rule("339.39", "22"), rule("3350", "2821"), rule("339.92", "2"),
             rule("33909295", "4"), rule("13", "14", "revenue"), rule("1321", "1411", "revenue")]

    def gfs(self, kind, code):
        return classify(self.RULES, kind, code)["gfs"]

    def test_most_specific_wins(self):
        self.assertEqual(self.gfs("revenue", "13210101"), "1411")
        self.assertEqual(self.gfs("revenue", "13999901"), "14")

    def test_types_are_separate(self):
        self.assertIsNone(best_rule(self.RULES, "revenue", "33903900"))

    def test_earlier_years_take_the_original_element(self):
        self.assertEqual(self.gfs("expenditure", "33909239"), "22")
        self.assertEqual(self.gfs("expenditure", "33909200"), "2")   # original element not given
        self.assertEqual(self.gfs("expenditure", "33909256"), "2")   # original element has no rule
        self.assertEqual(self.gfs("expenditure", "33909295"), "4")   # rule for the code itself
        self.assertEqual(self.gfs("expenditure", "33509239"), "2821")  # transfer: modality decides

    def test_tie_is_an_error(self):
        with self.assertRaises(ValueError):
            best_rule([rule("33.0", "1"), rule("339", "2")], "expenditure", "33900000")


class TestCodebook(unittest.TestCase):
    def test_every_rule_has_a_known_category_and_a_source(self):
        known = {c["gfs"] for c in read("codebook/categories.csv")}
        for r in read("codebook/rules.csv"):
            self.assertIn(r["gfs"], known)
            self.assertTrue(r["source"], r["pattern"])


if __name__ == "__main__":
    unittest.main()
