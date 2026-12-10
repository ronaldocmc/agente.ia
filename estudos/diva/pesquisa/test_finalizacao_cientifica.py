import copy
import json
import unittest
from pathlib import Path

from consolidar_bc10 import matrix
from e03_anotacao import agreement, compare, template as annotation_template
from e06_coleta import CHECKS, CONDITIONS, MEASURES, template as effort_template, validate

HERE = Path(__file__).resolve().parent
CORPUS = HERE / "CORPUS_NL_DEV_V1.json"


class FinalizationTests(unittest.TestCase):
    def test_matrix_reproducible_historical_and_limits(self):
        actual = matrix()
        self.assertEqual(actual, json.loads((HERE / "MATRIZ_BC10_V2.json").read_text()))
        self.assertIsNone(actual["ranking"])
        for c in actual["condicoes"]:
            self.assertEqual(c["fechamento"]["F"], {"num": 24, "den": 24})
            self.assertEqual(c["fechamento"]["P"], {"num": 18, "den": 18})
            self.assertTrue(all(c["fechamento"][k] is None for k in ("L", "E", "S")))
        self.assertEqual(actual["condicoes"][2]["primeira_rodada"]["F"]["num"], 0)
        self.assertEqual(actual["condicoes"][2]["ressalvas"]["envelopes"], 2)
        self.assertEqual(actual["condicoes"][4]["ressalvas"]["criterio_original"], 18)

    def test_blind_template_and_incomplete(self):
        a = annotation_template(CORPUS, "reviewer-a")
        self.assertEqual(len(a["annotations"]), 24)
        self.assertTrue(all(set(r) == {"id", "text", "authorized", "intent", "fields", "clarification", "risk", "reason"} and r["intent"] is None for r in a["annotations"]))
        with self.assertRaises(ValueError):
            compare(CORPUS, a, annotation_template(CORPUS, "reviewer-b"))

    def fake_annotations(self):
        # Somente fixture sintética de teste; não são anotações reais.
        a = annotation_template(CORPUS, "fixture-a")
        a["status"] = "complete"
        for r in a["annotations"]:
            r.update(intent="unknown", fields={}, clarification=True, risk="ambiguity", reason="fixture")
        b = copy.deepcopy(a)
        b["annotator"] = "fixture-b"
        return a, b

    def test_agreement_and_disagreements(self):
        a, b = self.fake_annotations()
        self.assertIsNone(compare(CORPUS, a, b)["operation"]["kappa"])
        b["annotations"][0].update(intent="total", clarification=False)
        result = compare(CORPUS, a, b)
        self.assertEqual(result["disagreements"], ["NL01"])
        self.assertAlmostEqual(result["operation"]["agreement"], 23/24)
        self.assertFalse(result["confirmatory"])
        self.assertAlmostEqual(agreement(["a", "a", "b", "b"], ["a", "b", "b", "b"])["kappa"], 0.5)

    def test_reject_changed_text_identity_duplicates(self):
        a, b = self.fake_annotations()
        b["annotations"][0]["text"] = "changed"
        with self.assertRaises(ValueError):
            compare(CORPUS, a, b)
        a, b = self.fake_annotations()
        b["annotator"] = a["annotator"].upper()
        with self.assertRaises(ValueError):
            compare(CORPUS, a, b)
        a, b = self.fake_annotations()
        b["annotations"][-1] = b["annotations"][0]
        with self.assertRaises(ValueError):
            compare(CORPUS, a, b)

    def test_effort_pending_and_order(self):
        with self.assertRaises(ValueError):
            validate(effort_template("fixture", CONDITIONS))
        with self.assertRaises(ValueError):
            effort_template("fixture", ["A01"] * 5)

    def test_effort_fixture_and_missing_values(self):
        data = effort_template("fixture", CONDITIONS)
        data.update(experience="fixture", environment="fixture")
        for r in data["records"]:
            r.update(status="complete", version="fixture", commit="fixture", evidence="fixture",
                     measures={k: 1 for k in MEASURES}, acceptance={k: True for k in CHECKS})
        self.assertEqual(validate(data)["complete"], 5)
        r = data["records"][0]
        r["measures"]["active_minutes"] = None
        with self.assertRaises(ValueError):
            validate(data)
        r.update(status="not_applicable", reason="fixture", measures={k: None for k in MEASURES},
                 acceptance={k: None for k in CHECKS})
        self.assertEqual(validate(data)["not_applicable"], 1)
        r["measures"]["active_minutes"] = 0
        with self.assertRaises(ValueError):
            validate(data)
