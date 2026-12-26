import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from annotation_sample import draw
from estimate_labour import CHOICES, blocks, estimate, is_cleaning, share


class CleaningTest(unittest.TestCase):
    def test_keywords_ignore_accents_and_case(self):
        for text in ("Varrição de ruas", "serviço de LIMPEZA", "coleta de resíduos", "coleta de lixo"):
            self.assertTrue(is_cleaning(text), text)
        for text in ("Plantões médicos", "acomodação"):
            self.assertFalse(is_cleaning(text), text)

    def test_choices_go_from_the_narrowest_to_the_widest(self):
        rows = [{"object": o, "cleaning": c} for o in ("mão de obra", "serviço com entrega") for c in (True, False)]
        self.assertEqual([sum(map(t, rows)) for t in CHOICES.values()], [1, 2, 3])


class EstimateTest(unittest.TestCase):
    def test_blocks_cover_each_item_once(self):
        found = blocks([{"item": i} for i in range(1, 251)])
        self.assertEqual([(a, b, len(p)) for a, b, p in found], [(1, 100, 100), (101, 200, 100), (201, 250, 50)])

    def test_equal_weights_are_a_simple_proportion(self):
        rows = [{"weight": 2.0, "y": i < 3} for i in range(10)]
        p, v = share(rows, lambda r: r["y"])
        self.assertAlmostEqual(p, 0.3)
        self.assertAlmostEqual(v, 0.3 * 0.7 / 9)

    def test_interval_covers_the_true_amount_with_part_of_the_sample(self):
        rng = random.Random(1)
        frame = {e: {i: rng.lognormvariate(0, 1.5) for i in range(3000)} for e in "ab"}
        truth = sum(v for f in frame.values() for i, v in f.items() if i % 3 == 0)
        amounts, hits, runs = {e: sum(f.values()) for e, f in frame.items()}, 0, 400
        for _ in range(runs):
            rows = [{"element": e, "y": i % 3 == 0, "weight": f[i] / p} for e, f in frame.items()
                    for i, p in draw(f, 150, rng).items()]
            rng.shuffle(rows)
            value, margin = estimate(rows[:120], amounts, lambda r: r["y"])
            hits += abs(value - truth) <= margin
        self.assertGreater(hits / runs, 0.90)


if __name__ == "__main__":
    unittest.main()
