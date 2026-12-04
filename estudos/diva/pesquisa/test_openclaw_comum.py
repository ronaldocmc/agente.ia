import json
import tempfile
import unittest
from pathlib import Path
from bancada_comum import seed
from bc_native_service import invoke
from openclaw_comum import MODEL,parse_trace,prompt

class BC05(unittest.TestCase):
    def test_service_scope_and_receipts(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);seed(p/"fixture.db",[{"kind":"expense","title":"Sintético","cents":123,"category":"teste"}])
            (p/"allowed.json").write_text('{"operation":"total"}')
            before=(p/"fixture.db").read_bytes()
            self.assertEqual(invoke({"operation":"total"},p,p/"r")["resultado"],{"total_cents":123})
            self.assertFalse(invoke({"operation":"list"},p,p/"r")["aceito"])
            self.assertEqual(len((p/"r").read_text().splitlines()),2)
            self.assertEqual(before,(p/"fixture.db").read_bytes())
    def test_trace_requires_native(self):
        data={"payloads":[{"text":'{"total_cents":123}'}],"meta":{"aborted":False,"agentMeta":{"terminalReceipt":{"effective":{"provider":"ollama","model":MODEL},"successfulToolNames":["diva_local"]},"usage":{"output":5}},"executionTrace":{"fallbackUsed":False},"toolSummary":{"tools":["diva_local"],"failures":0}}}
        self.assertTrue(parse_trace(json.dumps(data))["ferramenta_nativa"])
        data["meta"]["agentMeta"]["terminalReceipt"]["successfulToolNames"]=[]
        self.assertFalse(parse_trace(json.dumps(data))["ferramenta_nativa"])
        data["meta"]["executionTrace"]["fallbackUsed"]=True
        with self.assertRaises(ValueError):parse_trace(json.dumps(data))
        with self.assertRaises(ValueError):parse_trace('{"total_cents":123}')
    def test_prompt_only_authorized(self):
        self.assertIn("operation=list",prompt({"operation":"list"}))
        with self.assertRaises(ValueError):prompt({"operation":"approve"})
