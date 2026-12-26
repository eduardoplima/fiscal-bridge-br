import csv
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from classify_commitments import EXAMPLES, OBJECTS, by_rule, main, mcnemar, parse, scores, system_prompt, user_prompt

ACTIVITIES = ["atividade típica", "atividade de apoio", "não dá para saber"]


class ClassifyTest(unittest.TestCase):
    def test_parse_accepts_only_labels_of_the_codebook(self):
        good = '{"evidence": "plantões", "object": "mão de obra", "activity": "atividade típica"}'
        self.assertEqual(parse(good, ACTIVITIES)["object"], "mão de obra")
        for bad in ("", "sem json", '{"object": "outro", "activity": ""}', '{"object": "mão de obra", "activity": ""}',
                    '{"object": "não é serviço", "activity": "atividade típica"}', '{"object": '):
            with self.assertRaises(ValueError):
                parse(bad, ACTIVITIES)

    def test_prompt_has_every_label_and_no_more_than_the_annotator_saw(self):
        self.assertTrue(all(f'"{o}"' in system_prompt() for o in OBJECTS))
        text = user_prompt({"creditor_type": "PJ", "budget_function": "SAÚDE", "text": "CPF 123.456.789-09", "creditor_name": "ACME",
                            "element": "39"})
        self.assertNotIn("123.456", text)
        self.assertNotIn("ACME", text)
        self.assertNotIn("39", text)

    def test_rule_on_the_invented_texts(self):
        for r in csv.DictReader(open(EXAMPLES, encoding="utf-8")):
            self.assertEqual(by_rule(r["text"]), r["object"], r["text"])

    def test_scores_count_a_missing_prediction_as_an_error(self):
        table = {t[0]: t[1:] for t in scores([("mão de obra", "mão de obra"), ("mão de obra", None), ("não é serviço", "mão de obra")])}
        self.assertEqual(table["mão de obra"], (2, 0.5, 0.5, 0.5))
        self.assertEqual(table["não é serviço"], (1, 0.0, 0.0, 0.0))

    def test_mcnemar(self):
        self.assertEqual(mcnemar([1, 1, 0], [1, 1, 0]), 1.0)
        self.assertAlmostEqual(mcnemar([1] * 5, [0] * 5), 0.0625)

    def test_real_texts_are_not_sent_without_the_flag(self):
        with self.assertRaises(SystemExit):
            main(["items"])


if __name__ == "__main__":
    unittest.main()
