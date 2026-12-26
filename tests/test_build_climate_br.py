import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "scripts"))
from build_climate_br import climate_tags, number, read_code, tag

PAIRS = {("2040", "14RL"), ("2019", "4641")}
ACTIONS = {"14RL": {2016}, "8600": {2010}, "2019": {2010}, "20ZV": {2019}, "4641": {2019}}
PROGRAMMES = {"2040", "2019"}


def row(year, action, purpose, amount, programme="2040", category="2. Mitigação"):
    return {"Ano Exercício": str(year), "Ação": action, "Programa": programme, "Despesa (original)": amount,
            "Propósito Mudança Climática": purpose, "Categoria Mudança Climática": category}


class ReadCode(unittest.TestCase):
    def read(self, code):
        return read_code(code, PAIRS, ACTIONS, PROGRAMMES)

    def test_readings(self):
        self.assertEqual(self.read("204014RL"), ("programme+action", "2040", "14RL"))
        self.assertEqual(self.read("000020ZV"), ("action only", "", "20ZV"))
        self.assertEqual(self.read("86000011"), ("action+location", "", "8600"))
        self.assertEqual(self.read("99999999"), ("unresolved", "", ""))
        self.assertEqual(self.read("0000"), ("unresolved", "", ""))

    def test_programme_that_is_also_an_action_is_read_as_programme(self):
        self.assertEqual(self.read("201920ZV"), ("other programme", "2019", "20ZV"))
        self.assertEqual(self.read("20190000"), ("unresolved", "", ""))


class Tag(unittest.TestCase):
    def setUp(self):
        self.purposes, self.categories = climate_tags([
            row(2016, "14RL", "Principal", "1.000,50"),
            row(2016, "14RL", "Secundário Positivo", "10,00", "2084", "1. Mistas")])

    def test_programme_decides_between_purposes(self):
        self.assertEqual(tag(2016, "2040", "14RL", self.purposes), "principal")
        self.assertEqual(tag(2016, "2084", "14RL", self.purposes), "secondary")

    def test_mixed_without_programme_and_none_outside_the_list(self):
        self.assertEqual(tag(2016, "", "14RL", self.purposes), "mixed")
        self.assertEqual(tag(2017, "2040", "14RL", self.purposes), "none")

    def test_category_with_the_largest_amount(self):
        self.assertEqual(self.categories[2016, "14RL"], "2. Mitigação")

    def test_number(self):
        self.assertEqual([number(x) for x in ("1.000,50", "12.5", "")], [1000.5, 12.5, 0.0])


if __name__ == "__main__":
    unittest.main()
