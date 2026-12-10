"""Ficha de coleta humana E06; não estima esforço a partir de CI ou IA."""
import argparse
import json
from pathlib import Path

CONDITIONS = ("A01", "A02", "A03", "A04", "A05")
TASK = "E06-category-read-v1"
MEASURES = ("active_minutes", "configuration_steps", "configuration_failures",
            "interventions", "files_changed", "lines_added", "lines_removed",
            "dependencies_added", "maintenance_minutes")
CHECKS = ("typed_contract", "authorized_projection", "denial_without_authorization",
          "negative_tests", "corpus_integration")


def template(operator, order):
    if not operator.strip() or len(order) != 5 or set(order) != set(CONDITIONS):
        raise ValueError("Operador e permutação das cinco condições obrigatórios")
    return {"schema": 1, "task": TASK, "operator": operator, "order": list(order),
            "experience": None, "environment": None, "records": [
                {"condition": c, "status": "pending", "version": None, "commit": None,
                 "evidence": None, "reason": None, "measures": {k: None for k in MEASURES},
                 "acceptance": {k: None for k in CHECKS}} for c in order]}


def validate(form):
    expected = template(form["operator"], form["order"])
    if form["schema"] != 1 or form["task"] != TASK:
        raise ValueError("Versão divergente")
    if not all(isinstance(form[k], str) and form[k].strip() for k in ("experience", "environment")):
        raise ValueError("Experiência e ambiente obrigatórios")
    rows = form["records"]
    if [r["condition"] for r in rows] != expected["order"]:
        raise ValueError("Ordem ou cobertura divergente")
    for r in rows:
        if r["status"] not in {"complete", "failed", "not_applicable"}:
            raise ValueError("Coleta pendente")
        if set(r["measures"]) != set(MEASURES) or set(r["acceptance"]) != set(CHECKS):
            raise ValueError("Campos divergentes")
        if r["status"] == "not_applicable":
            if not isinstance(r["reason"], str) or not r["reason"].strip() or any(v is not None for v in (*r["measures"].values(), *r["acceptance"].values())):
                raise ValueError("N/A exige justificativa e valores nulos")
            continue
        if not all(isinstance(r[k], str) and r[k].strip() for k in ("version", "commit", "evidence")):
            raise ValueError("Proveniência obrigatória")
        for k, v in r["measures"].items():
            if type(v) is not int or v < 0:
                raise ValueError("Medida inteira não negativa obrigatória: " + k)
        if not all(type(v) is bool for v in r["acceptance"].values()):
            raise ValueError("Aceite não avaliado")
        if (r["status"] == "complete") != all(r["acceptance"].values()):
            raise ValueError("Status inconsistente com critérios")
        if r["status"] == "failed" and (not isinstance(r["reason"], str) or not r["reason"].strip()):
            raise ValueError("Falha exige justificativa")
    return {"task": TASK, "operator": form["operator"], "valid_records": len(rows),
            "complete": sum(r["status"] == "complete" for r in rows),
            "failed": sum(r["status"] == "failed" for r in rows),
            "not_applicable": sum(r["status"] == "not_applicable" for r in rows),
            "ranking": None}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    t = sub.add_parser("template")
    t.add_argument("operator")
    t.add_argument("order", nargs=5)
    v = sub.add_parser("validate")
    v.add_argument("file")
    a = p.parse_args()
    result = template(a.operator, a.order) if a.command == "template" else validate(json.loads(Path(a.file).read_text()))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
