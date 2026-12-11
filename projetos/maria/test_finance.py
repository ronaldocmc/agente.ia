import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from contextlib import closing
from finance import open_finance,prepare,decide,report

class FinanceTest(unittest.TestCase):
    def test_ledger(self):
        with TemporaryDirectory() as tmp:
            db=Path(tmp)/"finance.db"
            with closing(open_finance(db)) as c:
                payload={"kind":"expense","cents":25000,"category":"transporte","description":"teste","day":"2026-12-11"}
                a=prepare(c,payload)
                self.assertEqual(report(c,"2026-12-01","2026-12-31")["expense_cents"],0)
                decide(c,a["id"],True)
                self.assertTrue(decide(c,a["id"],True)["replayed"])
                b=prepare(c,{**payload,"cents":3200});decide(c,b["id"],True)
                d=prepare(c,{**payload,"cents":999});decide(c,d["id"],False)
                self.assertEqual(decide(c,d["id"],True)["status"],"rejected")
                i=prepare(c,{**payload,"kind":"income","cents":50000,"category":"receita"});decide(c,i["id"],True)
                for value in (True,0,-1,12.5,"250"):
                    with self.assertRaises(ValueError):prepare(c,{**payload,"cents":value})
                with self.assertRaises(ValueError):prepare(c,{**payload,"day":"2026-02-30"})
                with self.assertRaises(ValueError):decide(c,a["id"],"sim")
            with closing(open_finance(db)) as c:
                r=report(c,"2026-12-01","2026-12-31")
                self.assertEqual((r["income_cents"],r["expense_cents"],r["balance_cents"]),(50000,28200,21800))
                self.assertFalse(r["bank_balance"])
                self.assertEqual(len(r["entries"]),3)
                self.assertEqual(report(c,"2026-12-01","2026-12-31","transporte")["expense_cents"],28200)
                self.assertEqual(report(c,"2026-11-01","2026-11-30")["entries"],[])
                with self.assertRaises(ValueError):report(c,"2026-12-31","2026-12-01")
