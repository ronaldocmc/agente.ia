import copy
import json
import unittest

from e06_avaliador import TASK_FILE, expected, template, evaluate

TASK = json.loads(TASK_FILE.read_text())


def simulated_evidence():
    # Fixtures do avaliador, nunca registros de trabalho de operadores.
    report = template("A01")
    report.update(implementation_commit="fixture", capture_method="fixture")
    for c, r in zip(TASK["casos"], report["records"]):
        exp = expected(TASK, c)
        r.update(output=copy.deepcopy(exp["output"]), calls=copy.deepcopy(exp["calls"]),
                 before=copy.deepcopy(exp["state"]), after=copy.deepcopy(exp["state"]), evidence_ref="fixture")
    return report


class E06OracleTests(unittest.TestCase):
    def test_full_fixture_passes_without_effort_claim(self):
        result = evaluate(simulated_evidence())
        self.assertEqual(result["accepted"], 10)
        self.assertTrue(result["functional_gate"])
        self.assertFalse(result["human_effort_measured"])
        self.assertFalse(result["evidence_authenticity_verified"])

    def test_wrong_projection_and_duplicate_record(self):
        r = simulated_evidence()
        r["records"][0]["output"]["records"][0]["cents"] = 999
        r["records"][1]["output"]["records"].append(r["records"][1]["output"]["records"][0])
        result = evaluate(r)
        self.assertEqual(result["accepted"], 8)
        self.assertFalse(result["functional_gate"])

    def test_denied_leak_and_calls(self):
        r = simulated_evidence()
        r["records"][3]["output"]["records"] = []
        r["records"][4]["calls"] = [{"operation":"list_by_category","category":"transporte"}]
        self.assertEqual(evaluate(r)["accepted"], 8)

    def test_state_and_evidence(self):
        r = simulated_evidence()
        r["records"][0]["after"]["writes"] = 1
        r["records"][1]["before"]["records"].pop()
        r["records"][2]["evidence_ref"] = None
        self.assertEqual(evaluate(r)["accepted"], 7)

    def test_missing_duplicate_and_version(self):
        r = simulated_evidence()
        r["records"].pop()
        result = evaluate(r)
        self.assertEqual(result["missing_ids"], ["E06-10"])
        self.assertFalse(result["functional_gate"])
        r["records"].append(r["records"][0])
        with self.assertRaises(ValueError):
            evaluate(r)
        r = simulated_evidence()
        r["task_sha256"] = "0"*64
        with self.assertRaises(ValueError):
            evaluate(r)

    def test_order_irrelevant(self):
        r = simulated_evidence()
        r["records"][0]["output"]["records"].reverse()
        r["records"][0]["after"]["records"].reverse()
        self.assertTrue(evaluate(r)["functional_gate"])
