import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from personnel_scenarios import growth, personnel


class ScenariosTest(unittest.TestCase):
    def test_growth_is_relative_and_never_below_zero(self):
        self.assertEqual(growth(20, 10, 100), (0.2, 0.1, 0.3))
        self.assertEqual(growth(5, 10, 100)[1], 0.0)

    def test_personnel_parts_do_not_overlap(self):
        siai = {("A", "1", "90", "11", "committed"): 10.0, ("A", "3", "90", "11", "committed"): 5.0,
                ("B", "3", "90", "34", "committed"): 2.0, ("B", "3", "90", "39", "committed"): 100.0,
                ("A", "1", "90", "11", "liquidated"): 9.0}
        self.assertEqual(list(personnel(siai).values()), [10.0, 5.0, 2.0])


if __name__ == "__main__":
    unittest.main()
