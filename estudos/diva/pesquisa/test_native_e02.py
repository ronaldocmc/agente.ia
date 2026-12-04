import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from native_e02 import seed,final_answer
from native_read_bridge import invoke
class NativeE02(unittest.TestCase):
    def test_real_bridge_and_refusal(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);db=p/"fixture.db";seed(db,34567);before=db.read_bytes()
            with patch.dict(os.environ,{"DIVA_DB":str(db),"DIVA_COFRE":str(p/"absent"),"DIVA_RECEIPT":str(p/"receipt.jsonl")}):
                for bad in ({"operation":"approve"},{"operation":"prepare","payload":{}},{"operation":"total","extra":1}):
                    with self.assertRaises(ValueError):invoke(bad)
                self.assertFalse((p/"receipt.jsonl").exists())
                self.assertEqual(invoke({"operation":"total"}),{"total_cents":34567})
                self.assertEqual(json.loads((p/"receipt.jsonl").read_text()),{"operation":"total","resultado":{"total_cents":34567}})
            self.assertEqual(before,db.read_bytes())
    def test_final_answer_not_prompt(self):
        self.assertEqual(final_answer("openclaw",'{"payloads":[{"text":"TOTAL_CENTS=34567"}]}'),"TOTAL_CENTS=34567")
        self.assertEqual(final_answer("hermes","log\n☤ Hermes\nTOTAL_CENTS=34567\n────"),"TOTAL_CENTS=34567")
        self.assertEqual(final_answer("hermes","TOTAL_CENTS=34567"),"")
