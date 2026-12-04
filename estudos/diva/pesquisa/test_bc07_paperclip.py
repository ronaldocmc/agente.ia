import tempfile
import unittest
from pathlib import Path
from bancada_comum import seed
from bc07_paperclip import ReadService
from bc07_worker import request,review,work,save

class BC07Tests(unittest.TestCase):
    def test_service_and_review(self):
        with tempfile.TemporaryDirectory() as tmp,ReadService() as svc:
            p=Path(tmp);db=p/"fixture.db"
            seed(db,[{"kind":"expense","title":"Sintético","cents":123,"category":"teste"}]);before=db.read_bytes()
            svc.db=db;svc.allowed={"operation":"total"}
            scope={"nonce":"synthetic","entrada":svc.allowed};save(p/"scope.json",scope)
            q=work("consulta",p,svc.port,{"agent":"a","run":"r1","company":"c"})
            r=work("revisor",p,svc.port,{"agent":"b","run":"r2","company":"c"})
            self.assertEqual(r["resultado"],{"estado":"ok","dados":{"total_cents":123}})
            self.assertEqual(svc.calls,[{"operation":"total"}])
            self.assertEqual(before,db.read_bytes())
            q["nonce"]="old"
            with self.assertRaises(ValueError):review(q,scope,{"agent":"b","run":"r2","company":"c"})
            with self.assertRaises(ValueError):request(svc.port,{"operation":"list"})
    def test_no_scope(self):
        with ReadService() as svc:
            with self.assertRaises(ValueError):request(svc.port,{"operation":"total"})
            self.assertEqual(svc.calls,[{"operation":"total"}])
