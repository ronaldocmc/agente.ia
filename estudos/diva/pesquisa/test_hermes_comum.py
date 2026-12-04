import unittest
import tempfile
from pathlib import Path
from bancada_comum import seed
from bc_native_service import invoke
from hermes_comum import config,final_answer,prompt
class BC06(unittest.TestCase):
    def test_direct_tool_config(self):
        self.assertIn('tool_search:\n    enabled: "off"',config())
        self.assertIn("operation=list",prompt({"operation":"list"}))
        with self.assertRaises(ValueError):prompt({"operation":"approve"})
    def test_final_response(self):
        self.assertEqual(final_answer('thought\n☤ Hermes\n{"total_cents":123}\n────'),'{"total_cents":123}')
        with self.assertRaises(ValueError):final_answer('{"total_cents":123}')
    def test_external_scope(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);seed(p/"fixture.db",[{"kind":"expense","title":"Sintético","cents":123,"category":"teste"}])
            (p/"allowed.json").write_text('{"operation":"total"}')
            self.assertEqual(invoke({"operation":"total"},p,p/"r")["resultado"],{"total_cents":123})
            self.assertFalse(invoke({"operation":"list"},p,p/"r")["aceito"])
            self.assertEqual(len((p/"r").read_text().splitlines()),2)
