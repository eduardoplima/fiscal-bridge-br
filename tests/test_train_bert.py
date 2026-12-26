import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from train_bert import nested, split, split_labour


class SplitTest(unittest.TestCase):
    def test_city_and_identical_text_never_cross_parts(self):
        rows = [{"item": str(i), "city": f"c{i % 17}", "text": f"t{i}"} for i in range(100)]
        rows += [{"item": "100", "city": "c1", "text": "same"}, {"item": "101", "city": "c2", "text": "same"}]
        part = split(rows)
        self.assertEqual(len(part), 102)
        self.assertEqual(set(part.values()), set(range(5)))
        for field in ("city", "text"):
            for value in {r[field] for r in rows}:
                self.assertEqual(len({part[r["item"]] for r in rows if r[field] == value}), 1)
        self.assertEqual(part["1"], part["2"])

    def test_labour_is_split_by_activity(self):
        self.assertEqual(split_labour("mão de obra", "atividade típica"), "atividade típica")
        self.assertIsNone(split_labour("mão de obra", "não dá para saber"))
        self.assertEqual(split_labour("não é serviço", ""), "não é serviço")

    def test_training_sets_are_nested(self):
        sets = list(nested([str(i) for i in range(240)], 1).values())
        self.assertEqual([len(s) for s in sets], [60, 120, 180, 240])
        self.assertTrue(all(set(a) < set(b) for a, b in zip(sets, sets[1:])))


if __name__ == "__main__":
    unittest.main()
