import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from detection_experiment import (SIZES, omit, pick, smallest_detected, statistic, swap_element, swap_group, swap_in_both,
                                  threshold)

BOOKS = {("1", "11"): 50.0, ("3", "39"): 30.0, ("3", "30"): 20.0}


def seen(error, amount=10.0):
    after = error(BOOKS, dict(BOOKS), amount, random.Random(1))
    return [round(statistic(*after, c), 6) for c in ("totals", "groups", "elements")]


class ErrorTest(unittest.TestCase):
    def test_what_each_control_can_see(self):
        self.assertEqual(seen(omit), [0.1, 0.1, 0.1])
        self.assertEqual(seen(swap_group), [0, 0.1, 0.1])
        self.assertEqual(seen(swap_element), [0, 0, 0.1])
        self.assertEqual(seen(swap_in_both), [0, 0, 0])

    def test_the_original_is_not_changed(self):
        before = dict(BOOKS)
        for error in (omit, swap_group, swap_element, swap_in_both):
            error(BOOKS, dict(BOOKS), 10.0, random.Random(1))
        self.assertEqual(BOOKS, before)

    def test_error_that_does_not_fit(self):
        self.assertIsNone(pick(BOOKS, 60.0, random.Random(1)))
        self.assertFalse(swap_group(BOOKS, BOOKS, 60.0, random.Random(1)))


class AlarmTest(unittest.TestCase):
    def test_threshold_keeps_the_rate_of_false_alarms(self):
        values = [i / 100 for i in range(100)]
        self.assertEqual(sum(v > threshold(values, 0.05) for v in values), 5)
        self.assertEqual(sum(v > threshold(values, 0.0) for v in values), 0)

    def test_smallest_detected(self):
        n = len(SIZES)
        self.assertIsNone(smallest_detected([0.1] * n))
        self.assertEqual(smallest_detected([0.9] * n), SIZES[0])
        self.assertAlmostEqual(smallest_detected([0.6] + [1.0] * (n - 1)), (SIZES[0] + SIZES[1]) / 2)
        self.assertEqual(smallest_detected([0.9, 0.5] + [0.9] * (n - 2)), SIZES[1] + (SIZES[2] - SIZES[1]) * 0.75)
        self.assertEqual(smallest_detected([1.0] * (n - 1) + [None]), SIZES[0])
        self.assertIsNone(smallest_detected([None] * n))


if __name__ == "__main__":
    unittest.main()
