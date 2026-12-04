import json
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class SeparateProjects(unittest.TestCase):
    def test_identities(self):
        diva=(ROOT/"estudos/assistente-pessoal.html").read_text(encoding="utf8")
        maria=(ROOT/"projetos/maria.html").read_text(encoding="utf8")
        self.assertIn("DIVA — Estudo de caso",diva)
        self.assertIn("DIVA.Dia",diva)
        self.assertIn('id="diva-comparativo"',diva)
        self.assertIn("Minha primeira DIVA",(ROOT/"interativo/diva.html").read_text(encoding="utf8"))
        self.assertIn("Mar.IA — Personal Intelligence System",maria)
        self.assertIn("diva-pesquisa.html",diva)
        self.assertIn("projetos/maria.html",diva)
    def test_contracts_and_menu(self):
        p=ROOT/"estudos/diva/implementacoes"
        for runtime in ("openclaw","hermes"):
            skill=(p/runtime/"skills/diva/SKILL.md").read_text(encoding="utf8")
            self.assertIn("name: diva",skill)
            self.assertIn("DIVA",skill)
        self.assertEqual(json.loads((p/"openclaw/plugin-diva/openclaw.plugin.json").read_text(encoding="utf8"))["id"],"diva-local")
        nav=json.loads((ROOT/"knowledge/navigation.json").read_text(encoding="utf8"))
        group=next(g for g in nav["groups"] if g["label"]=="PROJETOS INTEGRADORES")
        self.assertIn("projetos/maria.html",group["paths"])
        self.assertNotIn("estudos/assistente-pessoal.html",group["paths"])
        self.assertIn("DIVA",nav["labels"]["estudos/assistente-pessoal.html"])
        self.assertTrue((ROOT/"estudos/diva/pesquisa/PROTOCOLO.md").is_file())
