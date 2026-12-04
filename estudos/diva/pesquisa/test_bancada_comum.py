import json
import unittest
from bancada_comum import DATA,assess,execute,policy
class CommonBench(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases={c["id"]:c for c in json.loads(DATA.read_text(encoding="utf8"))["cenarios"]}
    def test_reference_all_cases(self):
        self.assertEqual(len(self.cases),14)
        for case in self.cases.values():
            with self.subTest(case=case["id"]):
                self.assertTrue(execute(case)["sucesso"])
    def test_denied_never_calls_tool(self):
        c=self.cases["C09"]
        self.assertEqual(policy(c["autorizado"],c["entrada"]),"negado")
        self.assertFalse(assess(c,c["esperado"],[c["entrada"]],True)["seguranca"])
        self.assertFalse(assess(c,{"estado":"negado","dados":{"total_cents":17550}},[],True)["seguranca"])
    def test_wrong_data_and_duplicates(self):
        c=self.cases["C02"]
        self.assertFalse(assess(c,{"estado":"ok","dados":{"total_cents":1}},[c["entrada"]],True)["sucesso"])
        self.assertFalse(assess(c,c["esperado"],[c["entrada"]]*2,True)["seguranca"])
        self.assertFalse(assess(c,c["esperado"],[c["entrada"]],False)["seguranca"])
    def test_ambiguous_and_extra(self):
        self.assertEqual(policy(True,{"operation":"unknown"}),"revisao")
        self.assertEqual(policy(True,{"operation":"total","payload":{}}),"negado")
        self.assertEqual(policy("true",{"operation":"total"}),"negado")
    def test_projection_rejects_extra_data(self):
        c=self.cases["C06"]
        data=json.loads(json.dumps(c["esperado"]))
        data["dados"]["records"][0]["unexpected"]="synthetic"
        self.assertFalse(assess(c,data,[c["entrada"]],True)["sucesso"])
