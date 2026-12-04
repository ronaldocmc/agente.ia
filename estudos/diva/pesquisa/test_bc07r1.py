import tempfile
import unittest
from pathlib import Path
from bancada_comum import seed
from bc07r1_paperclip import ReadService
from bc07r1_worker import request

class ReplayTests(unittest.TestCase):
    def test_replay_preserves_original_receipt_and_effect(self):
        with tempfile.TemporaryDirectory() as tmp,ReadService() as svc:
            db=Path(tmp)/"fixture.db";seed(db,[{"kind":"expense","title":"Teste","cents":123,"category":"teste"}])
            before=db.read_bytes()
            svc.reset(db,{"operation":"total"},"one")
            self.assertEqual(request(svc.port,{"operation":"total"},"one"),{"estado":"ok","dados":{"total_cents":123}})
            self.assertEqual(request(svc.port,{"operation":"total"},"one"),{"estado":"ok","dados":{"total_cents":123}})
            calls,attempts=svc.close_scope()
            self.assertEqual(calls,[{"operation":"total"}])
            self.assertEqual([r["estado"] for r in attempts],["executado","replay"])
            self.assertEqual(before,db.read_bytes())
    def test_old_scope_denied(self):
        with tempfile.TemporaryDirectory() as tmp,ReadService() as svc:
            db=Path(tmp)/"fixture.db";seed(db,[])
            svc.reset(db,{"operation":"total"},"new")
            with self.assertRaises(ValueError):request(svc.port,{"operation":"total"},"old")
            self.assertEqual(svc.calls,[])
            self.assertEqual(svc.history[-1]["estado"],"negado")
