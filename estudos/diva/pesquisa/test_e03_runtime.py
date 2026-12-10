import copy
import json
import tempfile
import unittest
from pathlib import Path
from e03_runtime import BASE_DIGEST,MODEL,RUNTIMES,SMOKE,trace_receipt,isolate_command,selected_cases,run,consolidate
from e03_piloto import SYSTEM_R2


class Stub:
    variant="r2"
    system=SYSTEM_R2
    last={}
    def __call__(self,text):
        self.last={"receipt":{"inferences":1,"tool_attempts":[]}}
        return {"text":'{"operation":"unknown"}'}


class NativeTests(unittest.TestCase):
    def test_trace_real_model_and_tool(self):
        req={"event":"request","id":"a","endpoint":"/api/chat","model":MODEL}
        resp={"event":"response","id":"a","status":200,"tool_names":["diva_local"],"error":None}
        r=trace_receipt([req,resp])
        self.assertEqual(r["inferences"],1)
        self.assertEqual(r["tool_attempts"],["diva_local"])
        r=trace_receipt([dict(req,model="other"),resp])
        self.assertTrue(r["unexpected_model"])
        self.assertEqual(r["inferences"],0)

    def test_no_data_client(self):
        cmd=isolate_command(["docker","-v","/x/bc_native_client.py:/client.py:ro","image"])
        self.assertTrue(any(x.endswith("e03_tool_denied.py:/client.py:ro") for x in cmd))
        self.assertFalse(any("bc_native_client" in x for x in cmd))
        with self.assertRaises(ValueError):isolate_command(["docker","image"])

    def test_selection(self):
        _,a,all_cases=selected_cases("smoke",0,2)
        _,b,_=selected_cases("smoke",1,2)
        self.assertEqual(tuple(c["id"] for c in all_cases),SMOKE)
        self.assertEqual(len(a)+len(b),6)
        self.assertEqual(sum(c["autorizado"] is True for c in all_cases),5)

    def test_consolidate_missing_and_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for runtime in RUNTIMES:
                for i in range(2):
                    path=root/f"e03-native-{runtime}-{i}";path.mkdir()
                    meta={"base_digest":BASE_DIGEST,"alias_digest":"a"*64,"ollama_version":"fixture","runtime_version":runtime}
                    d=run(runtime,Stub(),meta,"smoke",i,2)
                    (path/"runtime.json").write_text(json.dumps(d))
            a=consolidate(root,"smoke",2)
            for c in a["conditions"].values():
                self.assertTrue(c["summary"]["collection_complete"])
                self.assertEqual(c["summary"]["inference_observed"],5)
            p=root/"e03-native-hermes-0/runtime.json"
            bad=json.loads(p.read_text());bad["metadata"]["alias_digest"]="b"*64
            p.write_text(json.dumps(bad))
            with self.assertRaises(ValueError):consolidate(root,"smoke",2)
            p.unlink()
            self.assertEqual(consolidate(root,"smoke",2)["conditions"]["hermes"]["summary"]["missing"],3)


    def test_openclaw_answer_without_tool_summary(self):
        from e03_runtime import openclaw_answer
        output={"payloads":[{"text":'{"operation":"total"}'}],"meta":{"aborted":False,
            "executionTrace":{"fallbackUsed":False},"agentMeta":{"terminalReceipt":{"effective":{"provider":"ollama","model":MODEL}}}}}
        self.assertEqual(openclaw_answer("log\n"+json.dumps(output)),('{"operation":"total"}',[]))
        output["meta"]["executionTrace"]["fallbackUsed"]=True
        with self.assertRaises(ValueError):openclaw_answer(json.dumps(output))
