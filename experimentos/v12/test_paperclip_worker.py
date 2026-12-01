import json
import tempfile
import unittest
from pathlib import Path
from paperclip_worker import ROLES,work,read
ROOT=Path(__file__).resolve().parents[2]
class WorkerTest(unittest.TestCase):
    def test_pipeline(self):
        with tempfile.TemporaryDirectory() as t:
            f=Path(t); raw=(ROOT/"laboratorios/paperclip-13/demandas.json").read_bytes()
            (f/"demandas.json").write_bytes(raw)
            for role in ROLES:work(role,f,{"agent":role,"run":"test-"+role,"company":"synthetic"})
            self.assertEqual(read(f/"revisor.json")["resultado"],{"parecer":"APROVAVEL","publicar":False,"decisao":"humana_pendente"})
            self.assertEqual((f/"demandas.json").read_bytes(),raw)
            self.assertEqual(read(f/"triagem.json")["resultado"][-1],{"id":"D05","destino":"REVISAR"})
    def test_missing_identity(self):
        with tempfile.TemporaryDirectory() as t:
            with self.assertRaises(ValueError):work("triagem",Path(t),{})
    def test_missing_input(self):
        with tempfile.TemporaryDirectory() as t:
            with self.assertRaises(FileNotFoundError):work("triagem",Path(t),{"agent":"a","run":"r","company":"c"})
if __name__=="__main__":unittest.main()
