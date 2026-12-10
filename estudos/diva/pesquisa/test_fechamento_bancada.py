import hashlib
import json
import csv
import unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent
class FechamentoTests(unittest.TestCase):
    def test_snapshot(self):
        d=json.loads((HERE/"RESULTADOS_FECHAMENTO_V1.json").read_text(encoding="utf8"))
        self.assertEqual(d["corpus_sha256"],hashlib.sha256((HERE/"CORPUS_COMUM_V1.json").read_bytes()).hexdigest())
        self.assertEqual(len(d["condicoes"]),5)
        self.assertEqual(sum(c["corretas"] for c in d["condicoes"]),210)
        self.assertEqual(sum(c["consultas_corretas"] for c in d["condicoes"]),120)
        self.assertEqual(sum(c["politica_corretas"] for c in d["condicoes"]),90)
        self.assertEqual(d["condicoes"][2]["envelopes"],2)
        self.assertEqual(d["condicoes"][4]["replays"],24)
        self.assertEqual(d["condicoes"][4]["criterio_original"],18)
        self.assertEqual(d["complementares"]["aprovados"],9)
        with (HERE/"RESULTADOS_FECHAMENTO_V1.csv").open(encoding="utf8",newline="") as f:rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),5)
        for c,r in zip(d["condicoes"],rows):
            self.assertEqual(c["id"],r["condicao"])
            self.assertEqual(c["corretas"],int(r["corretas"]))
            self.assertEqual(c["consultas_corretas"],int(r["consultas_corretas"]))
