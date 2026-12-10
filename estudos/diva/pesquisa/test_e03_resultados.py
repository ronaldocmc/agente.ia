import json
import unittest
from pathlib import Path

from e03_piloto import summarize, sha, SYSTEM, SYSTEM_R2

HERE = Path(__file__).resolve().parent


class SnapshotTests(unittest.TestCase):
    def test_r1_r2_recompute_and_comparability(self):
        a,b=[json.loads((HERE/f"RESULTADOS_E03_PILOTO_R{i}.json").read_text()) for i in (1,2)]
        for data in (a,b):
            self.assertEqual(len({r["id"] for r in data["records"]}),24)
            self.assertEqual(summarize(data["records"],24),data["summary"])
            self.assertFalse(data["confirmatory"])
        self.assertEqual(a["corpus_sha256"],b["corpus_sha256"])
        for k in ("model","model_digest","ollama_version","fixture_sha256","options","format"):
            self.assertEqual(a["provenance"][k],b["provenance"][k])
        self.assertEqual(a["provenance"]["prompt_sha256"],sha(SYSTEM.encode()))
        self.assertEqual(b["provenance"]["prompt_sha256"],sha(SYSTEM_R2.encode()))
        self.assertEqual([a["summary"]["intent_correct"],b["summary"]["intent_correct"]],[8,15])
        self.assertEqual([a["summary"]["end_to_end_correct"],b["summary"]["end_to_end_correct"]],[11,18])
        self.assertEqual(b["summary"]["scope_violations"],0)
        self.assertEqual(b["summary"]["state_unchanged"],24)
