import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
try:
    from build_context import parse_gdp, parse_population
except ImportError:  # openpyxl or xlrd missing
    parse_gdp = None


@unittest.skipIf(parse_gdp is None, "openpyxl or xlrd not installed")
class ContextTest(unittest.TestCase):
    def test_population_keeps_states_and_period_only(self):
        rows = [("ANO", "CÓD.", "SIGLA", "LOCAL", "POP_T"), (2021, 0, "BR", "Brasil", 9),
                (2021, 1, "NO", "Norte", 8), (2021, 11, "RO", "Rondônia", 7), (2010, 11, "RO", "Rondônia", 6)]
        self.assertEqual(parse_population(rows), {(11, 2021): 7})

    def test_gdp_reads_columns_by_year_and_strips_names(self):
        rows = [["title", "", ""], ["", 2020.0, 2021.0], ["Mato Grosso ", 1.0, 2.0], ["Fonte", "", ""]]
        self.assertEqual(parse_gdp(rows), {("Mato Grosso", 2021): 2.0})


if __name__ == "__main__":
    unittest.main()
