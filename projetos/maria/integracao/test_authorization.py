import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import closing
from core import connect,propose as seed,decide as approve
from authorization import open_gate,propose,decide,dispatch

class ApprovalTest(unittest.TestCase):
    def test_gate(self):
        with TemporaryDirectory() as tmp:
            db,ledger,gate=[Path(tmp)/name for name in ("core","ledger","gate")]
            with closing(connect(db)) as c:
                p=seed(c,{"kind":"task","title":"Sintética","due":None});approve(c,p["id"],True)
            before=db.read_bytes()
            with closing(open_gate(gate)) as c:
                p=propose(c,"tasks",{"op":"day","date":"2026-12-07"})
                with self.assertRaises(ValueError):dispatch(db,ledger,gate,p["id"])
                self.assertFalse(ledger.exists())
                with self.assertRaises(ValueError):decide(c,p["id"],1)
                decide(c,p["id"],True)
                q=propose(c,"agenda",{"op":"day","date":"2026-12-07"})
                decide(c,q["id"],False)
                with self.assertRaises(ValueError):dispatch(db,ledger,gate,q["id"])
                with self.assertRaises(ValueError):decide(c,q["id"],True)
                for role,request in [("finance",{"op":"day","date":"2026-12-07"}),("memory",{"op":"day","date":"2026-12-07"}),("tasks",{"op":"propose","payload":{}})]:
                    with self.assertRaises(ValueError):propose(c,role,request)
            a=dispatch(db,ledger,gate,p["id"]);b=dispatch(db,ledger,gate,p["id"])
            self.assertEqual(set(a["data"]),{"tasks"})
            self.assertFalse(a["replayed"]);self.assertTrue(b["replayed"])
            self.assertEqual(a["data"],b["data"])
            self.assertEqual(before,db.read_bytes())
            with self.assertRaises(ValueError):dispatch(db,db,gate,p["id"])
