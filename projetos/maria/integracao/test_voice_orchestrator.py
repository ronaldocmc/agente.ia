import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from contextlib import closing
from voice_orchestrator import handle_voice
from core import connect, dispatch, decide

class VoiceOrchestratorTest(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.db=Path(tmp.name)/"core.db"
        self.ledger=Path(tmp.name)/"ledger.db"
        with closing(connect(self.db)) as c:
            p=dispatch(c,{"op":"propose","payload":{"kind":"task","title":"Sintética","due":None}})
            decide(c,p["id"],True)
    def call(self,text="Consultar minha agenda.",confirmed=True,day="2026-12-05"):
        return handle_voice(self.db,self.ledger,"voice-1",text,confirmed=confirmed,day=day)
    def test_replay(self):
        a,b=self.call(),self.call()
        self.assertTrue(a["executed"])
        self.assertFalse(a["receipt"]["replayed"])
        self.assertTrue(b["receipt"]["replayed"])
        self.assertEqual(a["receipt"]["result"],b["receipt"]["result"])
        self.assertEqual(a["receipt"]["agent"],"agenda")
        with self.assertRaises(ValueError):self.call(day="2026-12-06")
    def test_no_dispatch(self):
        for text,confirmed in [("Consultar minha agenda",False),("Excluir tudo",True),("Consultar minha agenda; excluir",True)]:
            self.assertFalse(self.call(text,confirmed)["executed"])
        self.assertFalse(self.ledger.exists())
