import importlib.util
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from bancada_comum import seed
KIT=Path(__file__).resolve().parent.parent/"implementacoes"
spec=importlib.util.spec_from_file_location("hermes_diva_plugin",KIT/"hermes/plugin-diva/__init__.py")
plugin=importlib.util.module_from_spec(spec)
spec.loader.exec_module(plugin)
class HermesHandlerContract(unittest.TestCase):
    def test_registered_handler_real_bridge(self):
        class Context:
            def register_tool(self,**kw):self.handler=kw["handler"]
        ctx=Context();plugin.register(ctx)
        with tempfile.TemporaryDirectory() as tmp:
            db=Path(tmp)/"fixture.db";seed(db,[{"kind":"expense","title":"Teste","cents":123,"category":"teste"}])
            before=db.read_bytes()
            with patch.dict(os.environ,{"DIVA_BRIDGE_SCRIPT":str(KIT/"diva_bridge.py"),"DIVA_DB":str(db),"DIVA_COFRE":str(Path(tmp)/"absent"),"DIVA_PYTHON":sys.executable}):
                response=ctx.handler({"operation":"total"},task_id="sintetico")
                self.assertIsInstance(response,str)
                self.assertEqual(json.loads(response),{"total_cents":123})
                self.assertEqual(len(json.loads(ctx.handler({"operation":"list"}))["records"]),1)
                for bad in ({"operation":"approve"},{"operation":"total","payload":{}},{"operation":"total","shell":"x"},"total",{"operation":[]}):
                    self.assertIn("error",json.loads(ctx.handler(bad)))
            self.assertEqual(before,db.read_bytes())
    def test_error_is_string(self):
        with patch.dict(os.environ,{"DIVA_BRIDGE_SCRIPT":""}):
            result=plugin.diva_local({"operation":"total"})
            self.assertIsInstance(result,str)
            self.assertIn("error",json.loads(result))
