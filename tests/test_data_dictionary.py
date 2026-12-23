import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

try:
    import build_data_dictionary as dictionary
except ImportError:  # duckdb not installed
    dictionary = None


@unittest.skipUnless(dictionary and (ROOT / "data/interim/msc").exists(), "needs duckdb and data/interim")
class DataDictionary(unittest.TestCase):
    def test_every_field_is_documented(self):
        self.assertEqual(dictionary.missing_fields(), [])

    def test_no_entry_without_a_field(self):
        real = {(group, f) for group, path in dictionary.TABLES.values() for f, _ in dictionary.fields(path)}
        self.assertEqual(dictionary.documented() - real, set())


if __name__ == "__main__":
    unittest.main()
