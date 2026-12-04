import importlib.util
import json
import os
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from bridge import query
from worker import execute
from core import connect,propose,decide
spec=importlib.util.spec_from_file_location("maria_plugin",HERE/"plugin-maria"/"__init__.py")
plugin=importlib.util.module_from_spec(spec)
spec.loader.exec_module(plugin)
class Integration(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db=Path(self.tmp.name)/"maria.db"
        self.ledger=Path(self.tmp.name)/"receipts.db"
        with closing(connect(self.db)) as c:
            p=propose(c,{"kind":"task","title":"Tarefa fictícia","due":None})
            decide(c,p["id"],True)
    def test_read_only(self):
        before=self.db.read_bytes()
        self.assertEqual(query(self.db,{"op":"day","date":"2026-12-04"})["tasks"][0]["title"],"Tarefa fictícia")
        with self.assertRaises(ValueError):query(self.db,{"op":"propose","payload":{}})
        self.assertEqual(before,self.db.read_bytes())
    def test_plugin_contract(self):
        with patch.dict(os.environ,{"MARIA_LAB_MODE":"synthetic","MARIA_DB":str(self.db),"MARIA_BRIDGE_SCRIPT":str(HERE/"bridge.py")}):
            response=json.loads(plugin.maria_read({"op":"day","date":"2026-12-04"}))
            self.assertTrue(response["ok"])
            self.assertFalse(json.loads(plugin.maria_read({"op":"approve"}))["ok"])
    def test_worker_replay(self):
        job={"task_id":"test-1","agent":"agenda","request":{"op":"day","date":"2026-12-04"}}
        first=execute(self.db,self.ledger,job)
        second=execute(self.db,self.ledger,job)
        self.assertFalse(first["replayed"])
        self.assertTrue(second["replayed"])
        self.assertEqual(first["result"],second["result"])
        job["request"]["date"]="2026-12-05"
        with self.assertRaises(ValueError):execute(self.db,self.ledger,job)
    def test_role_denial(self):
        with self.assertRaises(ValueError):execute(self.db,self.ledger,{"task_id":"x","agent":"finance","request":{"op":"day","date":"2026-12-04"}})
if __name__=="__main__":unittest.main()
