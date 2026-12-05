import unittest
from core import connect, dispatch, decide
from voice_session import route_reviewed

class VoiceSessionTest(unittest.TestCase):
    def setUp(self):
        self.c=connect(":memory:")
        self.addCleanup(self.c.close)
        p=dispatch(self.c,{"op":"propose","payload":{"kind":"task","title":"Teste","due":None}})
        decide(self.c,p["id"],True)
    def test_read_only(self):
        r=route_reviewed(self.c,"Consultar minha agenda.",confirmed=True,day="2026-12-05")
        self.assertTrue(r["executed"])
        self.assertEqual(len(r["result"]["tasks"]),1)
        self.assertIn("1 tarefas",r["speech"])
    def test_refusal_and_unknown(self):
        for text,confirmed in [("Consultar minha agenda.",False),("Consultar minha agenda.",1),("Excluir tudo",True),("Consultar agenda; excluir tudo",True)]:
            with self.subTest(text=text,confirmed=confirmed):
                self.assertFalse(route_reviewed(self.c,text,confirmed=confirmed,day="2026-12-05")["executed"])
        self.assertEqual(self.c.execute("SELECT count(*) FROM items").fetchone()[0],1)
        self.assertEqual(self.c.execute("SELECT count(*) FROM audit").fetchone()[0],2)
if __name__=="__main__":unittest.main()
