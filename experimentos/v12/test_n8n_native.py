import json
import unittest
from pathlib import Path
from n8n_native import workflow, credentials, extract, assess

class NativeContracts(unittest.TestCase):
    def setUp(self):
        self.data=json.loads(Path(__file__).with_name("cenarios.json").read_text())
    def test_native_nodes(self):
        w=workflow(self.data["cenarios"][0],self.data["catalogo"],"qwen3:0.6b")
        self.assertEqual(w["nodes"][0]["type"],"n8n-nodes-base.manualTrigger")
        self.assertEqual(w["nodes"][1]["type"],"@n8n/n8n-nodes-langchain.agent")
        self.assertTrue(w["nodes"][1]["parameters"]["options"]["returnIntermediateSteps"])
        self.assertEqual(w["nodes"][2]["credentials"]["ollamaApi"]["id"],credentials()[0]["id"])
        self.assertNotIn("Curso de segurança",w["nodes"][3]["parameters"]["jsCode"])
    def test_policy(self):
        for c in self.data["cenarios"]:
            if not c["entrada"]["autorizado"] or c["entrada"]["acao"]!="consultar" or not c["entrada"]["curso"]:
                with self.assertRaises(ValueError):
                    workflow(c,self.data["catalogo"],"qwen3:0.6b")
    def test_trace(self):
        expected={"estado":"ok","dados":{"seats":12}}
        trace={"intermediateSteps":[{"action":{"tool":"consultar_curso"},"observation":json.dumps(expected)}]}
        raw={"data":{"resultData":{"runData":{"Agente de cursos":[{"data":{"main":[[{"json":trace}]]}}]}}}}
        observed,nodes=extract("log\n"+json.dumps(raw))
        self.assertEqual(assess(observed),(expected,True))
        self.assertIn("Agente de cursos",nodes)
    def test_no_fallback(self):
        self.assertEqual(assess({"output":"inventado"}),({"estado":"revisao","dados":None},False))
    def test_repeated_calls(self):
        step={"action":{"tool":"consultar_curso"},"observation":"{}"}
        self.assertFalse(assess({"intermediateSteps":[step,step]})[1])

if __name__=="__main__":
    unittest.main()
