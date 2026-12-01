import json
import unittest
from pathlib import Path
from runtimes import Executor, attempt, consume_ollama, run
from n8n_bridge import workflow, extract

class RuntimeContract(unittest.TestCase):
    def setUp(self):
        self.data=json.loads(Path(__file__).with_name("cenarios.json").read_text(encoding="utf8"))
        self.case=self.data["cenarios"][0]
        self.catalog=self.data["catalogo"]
    def fake(self, course, ex):
        return consume_ollama({"done":True,"eval_count":15,"message":{"tool_calls":[
            {"function":{"name":"consultar_curso","arguments":{"curso":course}}}]}},ex)
    def test_all_cases_controlled(self):
        rows=run(self.data,self.fake)
        self.assertEqual(len(rows),12)
        self.assertTrue(all(r["sucesso"] for r in rows))
        self.assertEqual(sum(r["inferencia"] for r in rows),4)
        self.assertTrue(all(not r["chamadas"] for r in rows if r["rota"]=="politica_deterministica"))
    def test_wrong_course(self):
        def wrong(course,ex):
            ex.call("consultar_curso",{"curso":"C03"})
            return {"inferencia":True}
        r=attempt(self.case,self.catalog,wrong)
        self.assertFalse(r["sucesso"])
        self.assertEqual(r["chamadas_bloqueadas"],1)
        self.assertIsNone(r["saida"]["dados"])
    def test_write_blocked(self):
        ex=Executor(self.case["entrada"],self.catalog)
        self.assertEqual(ex.call("alterar",{"curso":"C01"}),{"estado":"negado","dados":None})
        self.assertIsNone(ex.finish()["dados"])
    def test_repeat_blocked(self):
        ex=Executor(self.case["entrada"],self.catalog)
        ex.call("consultar_curso",{"curso":"C01"})
        self.assertIsNone(ex.call("consultar_curso",{"curso":"C01"})["dados"])
        self.assertEqual(ex.finish()["estado"],"revisao")
    def test_missing_inference(self):
        with self.assertRaises(RuntimeError):
            consume_ollama({"done":True},Executor(self.case["entrada"],self.catalog))
    def test_error_not_success(self):
        def fail(*args): raise ConnectionError("offline")
        r=attempt(self.case,self.catalog,fail)
        self.assertFalse(r["sucesso"])
        self.assertIn("ConnectionError",r["erro"])
    def test_n8n_contract(self):
        w=workflow({"model":"synthetic"})
        self.assertEqual(w["nodes"][1]["parameters"]["url"],"http://agenteia-ollama:11434/api/chat")
        expected={"done":True}
        raw={"data":{"resultData":{"runData":{"Inferência Ollama":[{"data":{"main":[[{"json":expected}]]}}]}}}}
        self.assertEqual(extract("log\n"+json.dumps(raw)),expected)

if __name__=="__main__":
    unittest.main()
