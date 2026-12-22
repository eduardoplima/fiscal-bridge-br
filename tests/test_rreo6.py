import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import rreo6


def row(acc, value, dc="C", nr=None, nd=None, fr="1500"):
    return {"conta_contabil": acc, "valor": value, "natureza_conta": dc,
            "natureza_receita": nr, "natureza_despesa": nd, "fonte_recursos": fr}


class Rreo6Test(unittest.TestCase):
    def test_revenue_rules(self):
        p = lambda nr, fr="1500": rreo6.is_primary_revenue(row("6212", 1, nr=nr, fr=fr))
        self.assertTrue(p("11125101") and p("71125101") and p("24145001") and p("22130101"))
        self.assertFalse(p("13210101") or p("73210101") or p("21110101") or p("22110201"))
        self.assertFalse(p("23110101") or p("29210101") or p(None))
        self.assertTrue(p("17115001"))
        self.assertFalse(p("17115001", fr="1800"))

    def test_expenditure_rules(self):
        p = lambda nd: rreo6.is_primary_expenditure(row("6221304", 1, nd=nd))
        self.assertTrue(p("31901100") and p("33919700") and p("45906500") and p("45909265"))
        self.assertFalse(p("32902100") or p("46907100") or p("45906600") or p("45909266") or p(None))

    def test_balance_signs_and_stages(self):
        got = rreo6.primary_balance([
            row("621200000", 100, nr="11125101"),
            row("621310100", 10, "D", nr="11125101"),
            row("621200000", 5, nr="72150211"),
            row("622130400", 40, nd="31901100"),
            row("622130400", 4, nd="31911300"),
            row("622130300", 99, nd="31901100"),
            row("632200000", 3, nd="33903900"),
            row("631400000", 2, nd="33903900"),
        ])
        self.assertEqual((got["revenue"], got["paid"], got["balance"]), (95, 44, 46))
        self.assertEqual((got["intra_revenue"], got["intra_expenditure"]), (5, 4))


if __name__ == "__main__":
    unittest.main()
