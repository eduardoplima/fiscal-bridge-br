import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
try:
    from check_descriptions import read_table
except ImportError:  # openpyxl missing
    read_table = None


@unittest.skipIf(read_table is None, "openpyxl not installed")
class ReadTableTest(unittest.TestCase):
    def test_code_column_is_found_by_header(self):
        rows = [("title",), (None, "C", "NR", "Especificação"), (None, "1", "11000000", " Impostos "),
                (None, "1", None, "x"), (None, "1", "note", "x")]
        self.assertEqual(read_table(rows, "NR"), {"11000000": "Impostos"})
        with self.assertRaises(ValueError):
            read_table(rows, "CONTA")


if __name__ == "__main__":
    unittest.main()
