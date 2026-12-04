import unittest
import tempfile
from pathlib import Path
from e04_e05_local import experiment,EXPECTED
class RegressaoNucleo(unittest.TestCase):
    def test_regressoes(self):
        for case in ("S03","S04","S05","P04"):
            with self.subTest(case=case),tempfile.TemporaryDirectory() as tmp:
                self.assertEqual(experiment(case,Path(tmp)),EXPECTED[case])
