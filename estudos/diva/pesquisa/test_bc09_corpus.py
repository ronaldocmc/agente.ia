import json
import unittest
from pathlib import Path
from bancada_comum import policy
HERE=Path(__file__).resolve().parent
class NLDevTests(unittest.TestCase):
    def test_schema_policy(self):
        d=json.loads((HERE/"CORPUS_NL_DEV_V1.json").read_text(encoding="utf8"))
        rows=d["cenarios"]
        self.assertEqual(len(rows),24)
        self.assertEqual(len({r["id"] for r in rows}),24)
        self.assertEqual(len({r["texto"] for r in rows}),24)
        self.assertIn("provisorios",d["natureza"])
        for r in rows:
            self.assertEqual(policy(r["autorizado"],r["rotulo_provisorio"]),r["rota_esperada"],r["id"])
        self.assertEqual({r["rota_esperada"] for r in rows},{"permitido","negado","revisao"})
    def test_not_structured_corpus(self):
        a=json.loads((HERE/"CORPUS_NL_DEV_V1.json").read_text(encoding="utf8"))
        b=json.loads((HERE/"CORPUS_COMUM_V1.json").read_text(encoding="utf8"))
        self.assertFalse({r["texto"] for r in a["cenarios"]}&{r["texto"] for r in b["cenarios"]})
