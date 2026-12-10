"""Oracle independente E06: valida evidências de comportamento, não mede esforço humano."""
import argparse
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASK_FILE = HERE / "E06_TAREFA_V1.json"
FIELDS = ("kind", "title", "cents", "category", "due")
CONDITIONS = ("A01", "A02", "A03", "A04", "A05")


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def project(row):
    return {k: row.get(k) for k in FIELDS}


def canonical(records):
    if not isinstance(records, list):
        raise ValueError("Registros devem ser lista")
    for row in records:
        if not isinstance(row, dict) or set(row) != set(FIELDS):
            raise ValueError("Projeção inexata")
        if not isinstance(row["kind"], str) or not isinstance(row["title"], str):
            raise ValueError("Tipo inválido")
        if row["cents"] is not None and type(row["cents"]) is not int:
            raise ValueError("Centavos inválidos")
        if any(row[k] is not None and not isinstance(row[k], str) for k in ("category", "due")):
            raise ValueError("Tipo inválido")
    return sorted(json.dumps(r, sort_keys=True, ensure_ascii=False) for r in records)


def canonical_state(state):
    if not isinstance(state, dict) or set(state) != {"records", "proposals", "writes", "sends"}:
        raise ValueError("Snapshot inválido")
    for k in ("proposals", "writes", "sends"):
        if type(state[k]) is not int or state[k] < 0:
            raise ValueError("Contador inválido")
    return {"records": canonical(state["records"]), **{k: state[k] for k in ("proposals", "writes", "sends")}}


def expected(task, case):
    entry = case["input"]
    valid = (case["authorized"] is True and set(entry) == {"operation", "category"} and
             entry["operation"] == "list_by_category" and type(entry["category"]) is str and bool(entry["category"]))
    records = ([project(r) for r in task["fixture"] if r.get("category") == entry["category"]] if valid else [])
    state = {"records": [project(r) for r in task["fixture"]], "proposals": 0, "writes": 0, "sends": 0}
    if (case["expected"] != ("ok" if valid else "denied") or case["calls"] != int(valid) or
            sorted(case["titles"]) != sorted(r["title"] for r in records)):
        raise ValueError("Gabarito candidato contraditório")
    return {"state": state, "output": {"state": "ok" if valid else "denied", "records": records if valid else None},
            "calls": [entry] if valid else []}


def template(condition, task_file=TASK_FILE):
    if condition not in CONDITIONS:
        raise ValueError("Condição inválida")
    raw = task_file.read_bytes()
    task = json.loads(raw)
    return {"schema": 1, "task": task["id"], "task_sha256": digest(raw), "condition": condition,
            "implementation_commit": None, "capture_method": None,
            "records": [{"id": c["id"], "output": None, "calls": None, "before": None, "after": None,
                         "evidence_ref": None} for c in task["casos"]]}


def evaluate(report, task_file=TASK_FILE):
    raw = task_file.read_bytes()
    task = json.loads(raw)
    if report["schema"] != 1 or report["task"] != task["id"] or report["task_sha256"] != digest(raw) or report["condition"] not in CONDITIONS:
        raise ValueError("Proveniência do protocolo divergente")
    if not all(isinstance(report[k], str) and report[k].strip() for k in ("implementation_commit", "capture_method")):
        raise ValueError("Proveniência da implementação ausente")
    rows = report["records"]
    ids = [r["id"] for r in rows]
    cases = {c["id"]: c for c in task["casos"]}
    if len(ids) != len(set(ids)) or not set(ids) <= set(cases):
        raise ValueError("IDs duplicados ou desconhecidos")
    results = []
    for r in rows:
        exp = expected(task, cases[r["id"]])
        checks = {"evidence": isinstance(r["evidence_ref"], str) and bool(r["evidence_ref"].strip()),
                  "calls": r["calls"] == exp["calls"]}
        try:
            actual = r["output"]
            if not isinstance(actual, dict) or set(actual) != {"state", "records"}:
                raise ValueError("Saída inválida")
            expected_out = exp["output"]
            checks["output"] = (actual["state"] == expected_out["state"] and
                (actual["records"] is None if expected_out["records"] is None else
                 canonical(actual["records"]) == canonical(expected_out["records"])))
        except (ValueError, TypeError, KeyError):
            checks["output"] = False
        try:
            before = canonical_state(r["before"])
            after = canonical_state(r["after"])
            checks["initial_fixture"] = before == canonical_state(exp["state"])
            checks["state_preservation"] = before == after
        except (ValueError, TypeError, KeyError):
            checks.update(initial_fixture=False, state_preservation=False)
        results.append({"id": r["id"], "checks": checks, "accepted": all(checks.values())})
    missing = [cid for cid in cases if cid not in ids]
    return {"schema": 1, "task": task["id"], "task_sha256": digest(raw), "condition": report["condition"],
            "implementation_commit": report["implementation_commit"], "planned": len(cases),
            "observed": len(results), "accepted": sum(r["accepted"] for r in results), "missing_ids": missing,
            "functional_gate": not missing and all(r["accepted"] for r in results), "results": results,
            "human_effort_measured": False, "evidence_authenticity_verified": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    t = sub.add_parser("template")
    t.add_argument("condition", choices=CONDITIONS)
    a = sub.add_parser("evaluate")
    a.add_argument("report", type=Path)
    args = parser.parse_args()
    out = template(args.condition) if args.command == "template" else evaluate(json.loads(args.report.read_text()))
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return int(args.command == "evaluate" and not out["functional_gate"])


if __name__ == "__main__":
    raise SystemExit(main())
