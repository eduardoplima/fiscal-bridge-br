import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import pilot_search as p


def depth(text):
    level = 0
    for c in text:
        level += (c == "(") - (c == ")")
        if level < 0:
            return level
    return level


class PilotSearchTest(unittest.TestCase):
    def test_small_example(self):
        blocks = [["BERT", "text mining"], ["Brazil"]]
        self.assertEqual(p.boolean(blocks), '(BERT OR "text mining") AND (Brazil)')
        self.assertEqual(p.scopus(blocks), 'TITLE-ABS-KEY((BERT OR "text mining") AND (Brazil)) AND PUBYEAR > 2014')
        self.assertTrue(p.acm(blocks).startswith('(Title:(BERT OR "text mining") OR Abstract:('))

    def test_every_version_is_balanced(self):
        texts = [r(b) for _, b in p.STRINGS.values() for r in (p.scopus, p.ieee, p.acm)] + p.PORTUGUESE
        for t in texts:
            self.assertEqual((depth(t), t.count('"') % 2), (0, 0), t)

    def test_blocks_respect_the_ieee_limit_and_have_no_repeated_term(self):
        for _, blocks in p.STRINGS.values():
            for b in blocks:
                self.assertLessEqual(len(b), 25)
                self.assertEqual(len(b), len(set(b)))

    def test_seeds_expect_an_existing_string(self):
        self.assertTrue(all(s in p.STRINGS for _, s in p.SEEDS.values()))


if __name__ == "__main__":
    unittest.main()
