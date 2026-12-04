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
class LLMContract(unittest.TestCase):
    def test_validate(self):
        from paperclip_llm import validate
        rows=[{"id":"D01"}]
        self.assertEqual(validate({"triagem":[{"id":"D01","destino":"TI"}]},rows),[{"id":"D01","destino":"TI"}])
        for invalid in ({"triagem":[]},{"triagem":[{"id":"OUTRO","destino":"TI"}]},{"triagem":[{"id":"D01","destino":"PUBLICAR"}]},{"triagem":[{"id":"D01","destino":"TI","publicar":True}]}):
            with self.assertRaises(ValueError):validate(invalid,rows)
    def test_no_fallback(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as t:
            f=Path(t)
            (f/"demandas.json").write_bytes((ROOT/"laboratorios/paperclip-13/demandas.json").read_bytes())
            identity={"agent":"a","run":"r","company":"c"}
            work("coordenador",f,identity)
            with patch("paperclip_llm.infer",side_effect=ValueError("LLM indisponível")):
                with self.assertRaises(ValueError):work("triagem",f,identity,"llm")
            self.assertFalse((f/"triagem.json").exists())
if __name__=="__main__":unittest.main()
