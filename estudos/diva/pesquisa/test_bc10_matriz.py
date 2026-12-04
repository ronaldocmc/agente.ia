import json
import unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent
class MatrixTests(unittest.TestCase):
    def test_derived_only(self):
        d=json.loads((HERE/"MATRIZ_BC10.json").read_text(encoding="utf8"))
        s=json.loads((HERE/"RESULTADOS_BC08.json").read_text(encoding="utf8"))
        self.assertEqual(d["corpus_sha256"],s["corpus_sha256"])
        self.assertIsNone(d["ranking"]);self.assertIsNone(d["pesos"])
        self.assertEqual(len(d["condicoes"]),len(s["condicoes"]))
        for a,b in zip(d["condicoes"],s["condicoes"]):
            self.assertEqual(a["id"],b["id"])
            self.assertEqual(a["F"],{"num":b["consultas_corretas"],"den":b["consultas"]})
            self.assertEqual(a["P"],{"num":b["politica_corretas"],"den":b["politica"]})
            self.assertEqual(a["I"],{"num":b["integridade"],"den":b["observadas"]})
            self.assertEqual(a["C"],{"num":b["observadas"],"den":42})
            self.assertTrue(all(a[k] is None for k in ("L","E","S")))
