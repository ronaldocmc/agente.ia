import json
import tempfile
import unittest
from pathlib import Path
from platform_probe import final_answer, prepare

class PlatformProbeTest(unittest.TestCase):
    def test_openclaw_final_not_metadata(self):
        self.assertEqual(final_answer("openclaw",json.dumps({"payloads":[{"text":"sem resposta"}],"meta":{"nonce":"AGENTEIA-123"}})),"sem resposta")
        self.assertEqual(final_answer("openclaw",json.dumps({"payloads":[{"text":"AGENTEIA-123"}]})),"AGENTEIA-123")
    def test_hermes_final_not_log(self):
        self.assertEqual(final_answer("hermes","skill: AGENTEIA-123\n☤ Hermes\nSem resposta\n────\nResume this session"),"Sem resposta")
        self.assertEqual(final_answer("hermes","☤ Hermes\nAGENTEIA-123\n────"),"AGENTEIA-123")
        self.assertEqual(final_answer("hermes","AGENTEIA-123"),"")
    def test_nonce_only_in_skill(self):
        for runtime in ("hermes","openclaw"):
            with tempfile.TemporaryDirectory() as folder:
                state,nonce=prepare(runtime,Path(folder),"agenteia-skills:64k")
                self.assertEqual(len([f for f in state.rglob("*") if f.is_file() and nonce in f.read_text()]),1)
                self.assertIn(nonce,next(state.rglob("SKILL.md")).read_text())
if __name__=="__main__":unittest.main()
