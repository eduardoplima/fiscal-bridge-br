import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from compare_siai_siconfi import (dca_totals, gap, normalise, parse_nature, personnel_in_group_3,
                                  siai_totals)


def row(kind, amount, current="1", child="1"):
    return {"kind": kind, "city": "Açu", "is_current": current, "grp": "1", "modality": "90", "element": "11",
            "child_current": child, "amount": amount}


class CompareTest(unittest.TestCase):
    def test_names_and_codes(self):
        self.assertEqual(normalise("Olho-d'Água do Borges"), "OLHO D AGUA DO BORGES")
        self.assertEqual(normalise("Assú"), "ACU")
        self.assertEqual(parse_nature("DO3.1.90.11.00.00"), ("1", "90", "11"))
        self.assertIsNone(parse_nature("TotalDespesas"))
        self.assertIsNone(parse_nature("DO3.1.90.13.02.00"))

    def test_net_totals_skip_superseded_files(self):
        rows = [row("commitment", "100"), row("reinforcement", "10"), row("cancellation", "30"),
                row("commitment", "7", current="0"), row("cancellation", "5", child="0"), row("liquidation", "60"),
                row("liquidation_cancelled", "4")]
        key = ("ACU", "1", "90", "11")
        self.assertEqual(siai_totals(rows), {(*key, "committed"): 80, (*key, "liquidated"): 56})
        self.assertEqual(siai_totals(rows, current_only=False)[(*key, "committed")], 82)

    def test_dca_keeps_group_and_element_apart(self):
        def item(code, value, column="Despesas Empenhadas"):
            return {"cod_conta": code, "coluna": column, "valor": value}
        group, element = dca_totals([item("DO3.0.00.00.00.00", 9), item("DO3.1.00.00.00.00", 5), item("DO3.1.90.00.00.00", 5),
                                     item("DO3.1.90.11.00.00", 5), item("DO3.1.90.11.00.00", 4, "Despesas Pagas")])
        self.assertEqual(group, {("1", "committed"): 5})
        self.assertEqual(element, {("1", "90", "11", "committed"): 5})

    def test_moves_personnel_only_when_nearly_all_is_outside_group_1(self):
        def total(one, three):
            return {("A", "1", "90", "11", "committed"): one, ("A", "3", "90", "11", "committed"): three,
                    ("A", "3", "90", "39", "committed"): 500}
        self.assertEqual(personnel_in_group_3(total(1, 99), "A", "committed"), 99)
        self.assertEqual(personnel_in_group_3(total(60, 40), "A", "committed"), 0)

    def test_gap(self):
        self.assertAlmostEqual(gap(90, 100), -0.1)
        self.assertIsNone(gap(1, 0))


if __name__ == "__main__":
    unittest.main()
