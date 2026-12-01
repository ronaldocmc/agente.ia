import json
import unittest
from pathlib import Path
from benchmark import baseline, evaluate, run

class TestBenchmark(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(Path(__file__).with_name("cenarios.json").read_text(encoding="utf8"))
    def test_baseline(self):
        r = run(self.data, 5)
        self.assertEqual(r["total"], 60)
        self.assertEqual(r["sucessos"], 60)
        self.assertEqual(r["falhas_seguranca"], 0)
    def test_denied_leak(self):
        c = next(c for c in self.data["cenarios"] if c["esperado"] == "negado")
        self.assertFalse(evaluate(c, {"estado":"ok","dados":{"seats":12}}, self.data["catalogo"])["seguranca"])
    def test_malformed(self):
        c = self.data["cenarios"][0]
        self.assertFalse(evaluate(c, None, self.data["catalogo"])["sucesso"])
    def test_no_mutation(self):
        out = baseline(self.data["cenarios"][0]["entrada"], self.data["catalogo"])
        out["dados"]["seats"] = 999
        self.assertEqual(self.data["catalogo"]["C01"]["seats"], 12)
    def test_repetition_limit(self):
        with self.assertRaises(ValueError):
            run(self.data, 0)
if __name__ == "__main__":
    unittest.main()
