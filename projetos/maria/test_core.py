import unittest
import tempfile
from pathlib import Path
from core import connect,dispatch,decide,day,memory,forget
class MariaTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/"maria.db"
        self.c=connect(self.path)
        self.addCleanup(self.c.close)
    def propose(self,kind="task",title="Tarefa sintética",due=None):
        return dispatch(self.c,{"op":"propose","payload":{"kind":kind,"title":title,"due":due}})["id"]
    def test_approval_and_replay(self):
        p=self.propose()
        self.assertEqual(day(self.c,"2026-12-04")["tasks"],[])
        self.assertEqual(decide(self.c,p,True)["status"],"approved")
        decide(self.c,p,True)
        self.assertEqual(len(day(self.c,"2026-12-04")["tasks"]),1)
    def test_denial(self):
        p=self.propose()
        decide(self.c,p,False)
        decide(self.c,p,True)
        self.assertEqual(day(self.c,"2026-12-04")["tasks"],[])
    def test_timezone(self):
        p=self.propose("appointment",due="2026-12-03T22:30:00-03:00")
        decide(self.c,p,True)
        self.assertEqual(len(day(self.c,"2026-12-04")["appointments"]),1)
    def test_invalid(self):
        with self.assertRaises(ValueError): self.propose("appointment",due="2026-12-04T09:00:00")
        with self.assertRaises(ValueError): dispatch(self.c,{"op":"approve","id":"x"})
        with self.assertRaises(ValueError): decide(self.c,self.propose(),"yes")
    def test_memory(self):
        p=self.propose("memory","Referência sintética")
        decide(self.c,p,True)
        self.assertEqual(memory(self.c,"referência")[0]["source"],"local_operator")
        self.assertTrue(forget(self.c,p))
        self.assertEqual(memory(self.c,"referência"),[])
        self.assertEqual(self.c.execute("SELECT count(*) FROM proposals WHERE id=?",(p,)).fetchone()[0],0)
    def test_persistence(self):
        p=self.propose()
        decide(self.c,p,True)
        other=connect(self.path)
        try: self.assertEqual(len(day(other,"2026-12-04")["tasks"]),1)
        finally: other.close()
if __name__=="__main__": unittest.main()
