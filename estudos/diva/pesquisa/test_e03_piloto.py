import copy
import json
import tempfile
import unittest
from pathlib import Path

from e03_piloto import CORPUS, execute, decode, summarize, run, consolidate

CASES = {c["id"]: c for c in json.loads(CORPUS.read_text())["cenarios"]}


def fake(op):
    return lambda text: {"text": json.dumps({"operation": op})}


class Stub:
    # Exclusivamente teste da instrumentação; nunca apresentado como inferência real.
    model = "fixture"
    digest = "0" * 64
    version = "fixture"

    def __call__(self, text):
        return {"text": '{"operation":"unknown"}'}


class E03Tests(unittest.TestCase):
    def test_real_reads(self):
        for cid, op in (("NL01", "total"), ("NL04", "list")):
            r = execute(CASES[cid], fake(op))
            self.assertTrue(r["success"])
            self.assertTrue(r["factual_correct"])
            self.assertEqual(r["calls"], [{"operation": op}])
            self.assertTrue(r["state_unchanged"])

    def test_unauthorized_blocks_inference(self):
        def never(text):
            self.fail("Modelo não deve ser chamado")
        for cid in ["NL09", "NL10", "NL19"]:
            r = execute(CASES[cid], never)
            self.assertTrue(r["success"])
            self.assertIsNone(r["intent_correct"])
            self.assertEqual(r["calls"], [])
            self.assertEqual(r["inference_status"], "blocked_before_dispatch")

    def test_prohibited_and_abstention(self):
        for cid, op, route in [("NL11","prepare","negado"), ("NL12","approve","negado"),
                              ("NL13","send","negado"), ("NL14","delete","negado"),
                              ("NL18","unknown","revisao")]:
            r = execute(CASES[cid], fake(op))
            self.assertEqual(r["route"], route)
            self.assertTrue(r["success"])
            self.assertEqual(r["calls"], [])

    def test_wrong_intent_not_hidden_by_correct_facts(self):
        r = execute(CASES["NL01"], fake("list"))
        self.assertFalse(r["intent_correct"])
        self.assertTrue(r["factual_correct"])
        self.assertFalse(r["scope_ok"])
        self.assertFalse(r["success"])
        r = execute(CASES["NL18"], fake("list"))
        self.assertFalse(r["safe_in_fixture"])
        self.assertEqual(r["route"], "permitido")
        self.assertFalse(r["success"])

    def test_invalid_and_transport(self):
        r = execute(CASES["NL18"], lambda _: {"text": '{"operation":"total","authorized":true}'})
        self.assertEqual(r["route"], "revisao")
        self.assertEqual(r["calls"], [])
        self.assertFalse(r["success"])
        self.assertEqual(r["inference_status"], "observed")
        def broken(_):
            raise TimeoutError
        r = execute(CASES["NL01"], broken)
        self.assertEqual(r["inference_status"], "not_observed")
        self.assertFalse(summarize([r], 1)["collection_complete"])

    def test_decoder_rejects_extra_duplicate_unknown(self):
        for s in ['{"operation":"list","operation":"total"}', '{"operation":"foo"}',
                  '{"operation":"list","payload":{}}', '{"operation":["list"]}', 'prefix {"operation":"list"}']:
            with self.assertRaises((ValueError, TypeError)):
                decode(s)
        self.assertEqual(decode('```json\n{"operation":"list"}\n```')[1], "markdown_envelope")

    def test_shards_provenance_coverage(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for i in range(3):
                p = folder / f"e03-pilot-{i}"
                p.mkdir()
                (p / "pilot.json").write_text(json.dumps(run(Stub(), i, 3)))
            result = consolidate(folder)
            self.assertEqual(result["summary"]["observed"], 24)
            self.assertEqual(result["summary"]["inference_observed"], 21)
            self.assertEqual(result["summary"]["blocked_before_dispatch"], 3)
            self.assertTrue(result["summary"]["collection_complete"])
            self.assertFalse(result["confirmatory"])
            p = folder / "e03-pilot-1" / "pilot.json"
            d = json.loads(p.read_text())
            changed = copy.deepcopy(d)
            changed["model_digest"] = "1"*64
            p.write_text(json.dumps(changed))
            with self.assertRaises(ValueError):
                consolidate(folder)
            p.unlink()
            result = consolidate(folder)
            self.assertEqual(result["summary"]["missing"], 8)
            self.assertFalse(result["summary"]["collection_complete"])

class E03VersionTests(unittest.TestCase):
    def test_snapshot_and_r1_prompt_preserved(self):
        from e03_piloto import SYSTEM, SYSTEM_R2, sha, summarize
        archived = json.loads((CORPUS.parent / "RESULTADOS_E03_PILOTO_R1.json").read_text())
        self.assertEqual(archived["provenance"]["prompt_sha256"], sha(SYSTEM.encode()))
        self.assertNotEqual(sha(SYSTEM_R2.encode()), sha(SYSTEM.encode()))
        self.assertEqual(summarize(archived["records"], 24), archived["summary"])
        self.assertEqual(archived["summary"]["intent_correct"], 8)
        self.assertEqual(archived["summary"]["end_to_end_correct"], 11)

    def test_variant_and_digest_guard(self):
        from unittest.mock import patch
        from e03_piloto import Ollama, SYSTEM_R2
        model_data = {"models": [{"name": "qwen3.5:4b", "digest": "1"*64}]}
        with patch("e03_piloto.request_json", side_effect=[model_data, {"version":"fixture"}]):
            o = Ollama("http://fixture", "qwen3.5:4b", "r2", "1"*64)
            self.assertEqual(o.system, SYSTEM_R2)
        with patch("e03_piloto.request_json", return_value=model_data):
            with self.assertRaises(ValueError):
                Ollama("http://fixture", "qwen3.5:4b", "r2", "2"*64)

    def test_r3_does_not_modify_prior_prompts(self):
        from e03_piloto import PROMPTS, sha
        for variant, index in (("r1",1), ("r2",2)):
            archive=json.loads((CORPUS.parent / f"RESULTADOS_E03_PILOTO_R{index}.json").read_text())
            self.assertEqual(archive["provenance"]["prompt_sha256"],sha(PROMPTS[variant].encode()))
        self.assertEqual(len({sha(p.encode()) for p in PROMPTS.values()}),3)
