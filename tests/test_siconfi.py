import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from siconfi import RAW, cache_path


class CachePathTest(unittest.TestCase):
    def test_readable_and_distinct(self):
        p = dict(id_ente=24, an_referencia=2023, me_referencia=12, classe_conta=6)
        path = cache_path("msc_orcamentaria", p)
        self.assertEqual(path.relative_to(RAW).as_posix(),
                         "msc_orcamentaria/2023/24/classe_conta=6_me_referencia=12.json.gz")
        others = [{**p, "offset": 5000}, {**p, "classe_conta": 5}, {**p, "id_ente": 25}]
        self.assertEqual(len({path, *(cache_path("msc_orcamentaria", o) for o in others)}), 4)


if __name__ == "__main__":
    unittest.main()
