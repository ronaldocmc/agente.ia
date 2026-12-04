import json
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]

class MariaIdentity(unittest.TestCase):
    def test_visible_identity(self):
        p=(ROOT/"estudos/assistente-pessoal.html").read_text(encoding="utf8")
        self.assertIn("Mar.IA — Estudo de caso",p)
        self.assertIn('id="identidade-maria"',p)
        self.assertIn("Mar.IA Dia",p)
        self.assertNotIn("Digital Intelligence for Virtual Assistance",p)
        self.assertIn('id="diva-comparativo"',p)
        self.assertIn("interativo/diva.html",p)
        self.assertIn("Minha primeira Mar.IA",(ROOT/"interativo/diva.html").read_text(encoding="utf8"))
    def test_contracts_unchanged(self):
        p=ROOT/"estudos/diva/implementacoes"
        for runtime in ("openclaw","hermes"):
            skill=(p/runtime/"skills/diva/SKILL.md").read_text(encoding="utf8")
            self.assertIn("name: diva",skill)
            self.assertIn("Mar.IA",skill)
        plugin=json.loads((p/"openclaw/plugin-diva/openclaw.plugin.json").read_text(encoding="utf8"))
        self.assertEqual(plugin["id"],"diva-local")
        self.assertIn("diva_local",(p/"openclaw/plugin-diva/index.ts").read_text(encoding="utf8"))
        self.assertIn("DIVA_BRIDGE_SCRIPT",(p/"openclaw/plugin-diva/index.ts").read_text(encoding="utf8"))
    def test_navigation(self):
        nav=json.loads((ROOT/"knowledge/navigation.json").read_text(encoding="utf8"))
        reg=json.loads((ROOT/"knowledge/registry.json").read_text(encoding="utf8"))
        self.assertIn("Mar.IA",nav["labels"]["estudos/assistente-pessoal.html"])
        self.assertTrue(any(x["url"]=="estudos/assistente-pessoal.html" and "Mar.IA" in x["title"] for x in reg["search"]))
