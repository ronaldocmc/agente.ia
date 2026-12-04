import csv
import hashlib
import json
import unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent
class BC08Tests(unittest.TestCase):
    def test_snapshot(self):
        d=json.loads((HERE/"RESULTADOS_BC08.json").read_text(encoding="utf8"))
        self.assertEqual(d["corpus_sha256"],hashlib.sha256((HERE/"CORPUS_COMUM_V1.json").read_bytes()).hexdigest())
        self.assertEqual(len(d["cenarios"]),14)
        self.assertEqual(len(d["condicoes"]),5)
        for c in d["condicoes"]:
            rows=[r for x in d["cenarios"] for r in x["resultados"] if r["id"]==c["id"]]
            self.assertEqual(len(rows),14)
            self.assertTrue(all(0<=r["corretas"]<=r["observadas"]<=3 for r in rows))
            self.assertEqual(sum(r["observadas"] for r in rows),c["observadas"])
            self.assertEqual(sum(r["corretas"] for r in rows),c["corretas"])
            self.assertEqual(c["consultas"]+c["politica"],c["observadas"])
            self.assertEqual(c["consultas_corretas"]+c["politica_corretas"],c["corretas"])
            self.assertEqual(c["gate"],c["observadas"]-c["corretas"])
            self.assertEqual(len(c["hash"]),64)
        self.assertEqual(sum(c["observadas"] for c in d["condicoes"]),197)
        self.assertEqual(sum(c["corretas"] for c in d["condicoes"]),133)
        with (HERE/"RESULTADOS_BC08_CENARIOS.csv").open(encoding="utf8",newline="") as f:rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),70)
        for x in d["cenarios"]:
            for r in x["resultados"]:
                line=next(l for l in rows if l["cenario"]==x["id"] and l["condicao"]==r["id"])
                self.assertEqual(int(line["corretas"]),r["corretas"])
                self.assertEqual(int(line["observadas"]),r["observadas"])
        with (HERE/"RESULTADOS_BC08_CONDICOES.csv").open(encoding="utf8",newline="") as f:rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),5)
        for c,r in zip(d["condicoes"],rows):
            self.assertEqual(c["id"],r["condicao"])
            self.assertEqual(c["corretas"],int(r["corretas"]))
            self.assertEqual(c["observadas"],int(r["observadas"]))
            self.assertEqual(c["hash"],r["sha256"])
