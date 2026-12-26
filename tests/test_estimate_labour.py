import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from annotation_sample import draw
from estimate_labour import estimate, share


class EstimateTest(unittest.TestCase):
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
