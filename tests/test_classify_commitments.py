import csv
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from classify_commitments import (EXAMPLES, OBJECTS, bert_labels, by_rule, holm, main, paired_bootstrap, parse, request_body,
                                  scores, system_prompt, user_prompt)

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

    def test_request_follows_the_kind_of_model(self):
        row = {"creditor_type": "PJ", "budget_function": "SAÚDE", "text": "x"}
        plain, reasoning = request_body("DeepSeek-V4-Flash", "s", row), request_body("gpt-5.1", "s", row)
        self.assertEqual((plain["temperature"], plain["max_tokens"]), (0, 4000))
        self.assertIn("max_completion_tokens", reasoning)
        self.assertFalse({"temperature", "max_tokens"} & set(reasoning))

    def test_holm(self):
        for found, expected in zip(holm([0.01, 0.04, 0.03]), [0.03, 0.06, 0.06]):
            self.assertAlmostEqual(found, expected)

    def test_bootstrap_sees_a_clear_difference_and_no_difference(self):
        good = [[(o, o, "outro") for o in OBJECTS]] * 20
        difference, low, _, p = paired_bootstrap(good, 200)
        self.assertEqual((difference, low), (1.0, 1.0))
        self.assertLess(p, 0.05)
        self.assertEqual(paired_bootstrap([[(o, o, o) for o in OBJECTS]] * 5, 200)[3], 1.0)

    def test_bert_label_is_that_of_the_mean_probability(self):
        records = [{"seed": s, "fraction": 1.0, "probabilities": {"1": v}} for s, v in ((1, [0.6, 0.4, 0, 0]), (2, [0.1, 0.9, 0, 0]))]
        seeds, together = bert_labels(records)
        self.assertEqual((seeds[1]["1"], seeds[2]["1"], together["1"]), (OBJECTS[0], OBJECTS[1], OBJECTS[1]))

    def test_real_texts_are_not_sent_without_the_flag(self):
        for args in (["items"], ["items", "gpt-4.1"], ["test", "unknown"]):
            with self.assertRaises(SystemExit):
                main(args)


if __name__ == "__main__":
    unittest.main()
