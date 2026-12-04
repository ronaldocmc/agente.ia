import json
import tempfile
import unittest
from pathlib import Path
from bancada_comum import seed
from n8n_comum_bridge import invoke

class NativeCommonTests(unittest.TestCase):
    def test_receipts_and_scope(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);db=p/"fixture.db";seed(db,[{"kind":"expense","title":"Sintético","cents":372,"category":"teste"}])
            before=db.read_bytes();r=p/"receipts.jsonl"
            (p/"allowed.json").write_text('{"operation":"total"}')
            self.assertEqual(invoke({"operation":"total"},p,r),{"aceito":True,"resultado":{"total_cents":372}})
            self.assertFalse(invoke({"operation":"list"},p,r)["aceito"])
            self.assertFalse(invoke({"operation":"prepare","payload":{}},p,r)["aceito"])
            self.assertEqual(len(r.read_text().splitlines()),3)
            self.assertEqual(before,db.read_bytes())
    def test_no_scope(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);(p/"allowed.json").write_text("null")
            self.assertFalse(invoke({"operation":"total"},p,p/"r")["aceito"])
            self.assertFalse((p/"fixture.db").exists())
