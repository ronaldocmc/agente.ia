import unittest
from contextlib import closing
from tempfile import TemporaryDirectory
from pathlib import Path
from bridge import query
from core import connect,propose,decide
from specialists import specialist,REQUESTS
class Specialists(unittest.TestCase):
    def test_roles_and_replay(self):
        with TemporaryDirectory() as tmp:
            db=Path(tmp)/"db";ledger=Path(tmp)/"ledger"
            with closing(connect(db)) as c:
                for kind,title,due in [("task","T",None),("memory","MARIA-MEM",None),("appointment","A","2026-12-05T10:00:00+00:00"),("reminder","R","2026-12-05T09:00:00+00:00")]:
                    p=propose(c,dict(kind=kind,title=title,due=due));decide(c,p["id"],True)
            before=db.read_bytes()
            for role,key,title in [("agenda","appointments","A"),("tasks","tasks","T"),("memory","memories","MARIA-MEM"),("routines","reminders","R")]:
                a=specialist(db,ledger,"t",role);b=specialist(db,ledger,"t",role)
                self.assertEqual(set(a["data"]),{key})
                self.assertEqual(a["data"][key][0]["title"],title)
                self.assertFalse(a["replayed"]);self.assertTrue(b["replayed"])
            with self.assertRaises(ValueError):specialist(db,ledger,"t","finance")
            self.assertEqual(before,db.read_bytes())
