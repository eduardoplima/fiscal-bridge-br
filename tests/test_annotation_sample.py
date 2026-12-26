import random
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from annotation_sample import draw, extra_items, items, margin, mask, refuse_if_annotated


class MarginTest(unittest.TestCase):
    def test_one_stratum_is_the_simple_formula(self):
        self.assertAlmostEqual(margin({"a": 5}, {"a": 100}), 0.098)

    def test_strata_weigh_by_amount(self):
        self.assertAlmostEqual(margin({"a": 3, "b": 1}, {"a": 100, "b": 100}), 0.098 * (0.75**2 + 0.25**2) ** 0.5)


class ExtraItemsTest(unittest.TestCase):
    def test_reaches_the_target_and_not_more(self):
        self.assertEqual(extra_items({"a": 1}, {"a": 300}, "a", 0.05), 85)  # 385 is the textbook size for 5%
        self.assertEqual(extra_items({"a": 1}, {"a": 400}, "a", 0.05), 0)


class DrawTest(unittest.TestCase):
    amounts = {"big": 1000.0, "zero": 0.0, "negative": -5.0, **{f"s{i}": 1.0 + i % 7 for i in range(100)}}

    def test_size_certainty_and_exclusions(self):
        for seed in range(50):
            s = draw(self.amounts, 10, random.Random(seed))
            self.assertEqual(len(s), 10)
            self.assertEqual(s["big"], 1.0)
            self.assertFalse({"zero", "negative"} & set(s))
            self.assertTrue(all(0 < p <= 1 for p in s.values()))

    def test_weighted_total_equals_the_population(self):
        s = draw(self.amounts, 10, random.Random(1))
        self.assertAlmostEqual(sum(self.amounts[k] / p for k, p in s.items()),
                               sum(v for v in self.amounts.values() if v > 0))

    def test_inclusion_follows_the_probability(self):
        runs = [draw(self.amounts, 10, random.Random(i)) for i in range(4000)]
        small = {k: v for k, v in self.amounts.items() if k.startswith("s")}
        for k in ("s0", "s6"):
            expected = 9 * small[k] / sum(small.values())
            self.assertAlmostEqual(sum(k in r for r in runs) / 4000, expected, delta=0.03)

    def test_takes_everything_when_the_frame_is_small(self):
        self.assertEqual(draw({"a": 1.0, "b": 9.0}, 5, random.Random(0)), {"a": 1.0, "b": 1.0})


class MaskTest(unittest.TestCase):
    def test_cpf_is_masked_and_other_numbers_stay(self):
        self.assertEqual(mask("CPF 123.456.789-09  ref"), "CPF [CPF] ref")
        self.assertEqual(mask("12345678909"), "[CPF]")
        for text in ("CNPJ 12.345.678/0001-95", "12345678000195", "processo 123/2024", "R$ 1.234.567,89"):
            self.assertEqual(mask(text), text)
        self.assertEqual(mask(None), "")


class ItemsTest(unittest.TestCase):
    key = [{"item": "1", "id": "9", "city": "X", "element": "39", "net_amount": "5"}]
    texts = [{"id": "9", "text": "Ana  12345678909", "creditor_type": "PF", "creditor_name": "", "budget_function": "Saúde"}]

    def test_items_hide_the_key_and_mask_the_text(self):
        self.assertEqual(items(self.key, self.texts), [
            {"item": "1", "text": "Ana [CPF]", "creditor_type": "PF", "creditor_name": "", "budget_function": "Saúde"}])

    def test_refuses_texts_of_another_draw_and_wide_characters(self):
        for texts in ([], [self.texts[0] | {"text": "\U0001F600"}]):
            with self.assertRaises(SystemExit):
                items(self.key, texts)

    def test_refuses_to_replace_annotated_items(self):
        with tempfile.TemporaryDirectory() as d:
            labels = Path(d) / "labels.csv"
            refuse_if_annotated(labels)
            labels.touch()
            with self.assertRaises(SystemExit):
                refuse_if_annotated(labels)


if __name__ == "__main__":
    unittest.main()
