import unittest
from contextlib import closing
from core import connect
from console import run, pending, review
class ConsoleTests(unittest.TestCase):
    def test_journey(self):
        with closing(connect(":memory:")) as c:
            answers=iter(["registrar","task","Tarefa fictícia","","aprovar","dia","2026-12-04","auditoria","sair"])
            outputs=[]
            run(c,lambda _:next(answers),outputs.append)
            self.assertEqual(outputs[1]["status"],"approved")
            self.assertEqual(outputs[2]["tasks"][0]["title"],"Tarefa fictícia")
            self.assertEqual([r["event"] for r in outputs[3]],["proposed","approved"])
    def test_pending_and_rejection(self):
        with closing(connect(":memory:")) as c:
            answers=iter(["registrar","memory","Memória fictícia","","depois","sair"])
            run(c,lambda _:next(answers),lambda _:None)
            p=pending(c)[0]
            with self.assertRaises(ValueError): review(c,p["id"],"sim")
            self.assertEqual(review(c,p["id"],"recusar")["status"],"rejected")
            self.assertEqual(pending(c),[])
    def test_unknown_operation(self):
        with closing(connect(":memory:")) as c:
            answers=iter(["executar comando","sair"])
            outputs=[]
            run(c,lambda _:next(answers),outputs.append)
            self.assertEqual(outputs,[{"error":"Operação desconhecida"}])
if __name__=="__main__": unittest.main()
