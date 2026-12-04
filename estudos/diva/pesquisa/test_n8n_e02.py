import json
import unittest
from n8n_e02 import workflow,extract
class N8NE02Tests(unittest.TestCase):
    def test_workflow_fixed_destination(self):
        w=workflow("D01",1,{"operation":"total"})
        self.assertEqual(w["nodes"][-1]["parameters"]["url"],"http://diva-e02-bridge:8080/consulta")
        self.assertEqual(len(w["nodes"]),3)
        self.assertNotIn("credentials",json.dumps(w))
    def test_trace_required(self):
        with self.assertRaises(ValueError):extract('{"aceito":true,"resultado":{}}')
    def test_trace(self):
        r={"aceito":False,"resultado":{}}
        raw=json.dumps({"data":{"resultData":{"runData":{"Iniciar":[],"Entrada estruturada":[],"Ponte DIVA":[{"data":{"main":[[{"json":r}]]}}]}}}})
        self.assertEqual(extract(raw)[0],r)
