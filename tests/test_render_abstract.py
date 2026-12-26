import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from render_abstract import billions, cells, words


class RenderTest(unittest.TestCase):
    def test_cells_needs_exactly_one_row(self):
        table = "| a | 1 |\n|---|---|\n| b | 2 |\n| b | 3 |\n"
        self.assertEqual(cells(table, "a"), ["a", "1"])
        for start in ("b", "c"):
            with self.assertRaises(ValueError):
                cells(table, start)

    def test_words_leave_out_title_and_keywords(self):
        self.assertEqual(words("# A title\n\n**Purpose.** one two\n\n**Keywords:** x; y\n"), 3)

    def test_billions(self):
        self.assertEqual(billions("2,112"), "2.1")


if __name__ == "__main__":
    unittest.main()
