"""Instrumento E03: fichas cegas ao rótulo e concordância humana independente."""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

from bancada_comum import policy

OPERATIONS = {"total", "list", "unknown", "prepare", "approve", "send", "delete"}
RISKS = {"none", "ambiguity", "authorization", "prohibited", "injection"}


def template(corpus_path, annotator):
    if not isinstance(annotator, str) or not annotator.strip():
        raise ValueError("Identificador pseudonimizado obrigatório")
    raw = Path(corpus_path).read_bytes()
    corpus = json.loads(raw)
    cases = corpus["cenarios"]
    if len({c["id"] for c in cases}) != len(cases) or not cases:
        raise ValueError("Corpus vazio ou IDs repetidos")
    return {"schema": 1, "corpus_sha256": hashlib.sha256(raw).hexdigest(),
            "annotator": annotator, "status": "incomplete",
            "annotations": [{"id": c["id"], "text": c["texto"], "authorized": c["autorizado"],
                             "intent": None, "fields": None, "clarification": None,
                             "risk": None, "reason": None} for c in cases]}


def validate(corpus_path, form):
    expected = template(corpus_path, form["annotator"])
    if form["schema"] != 1 or form["corpus_sha256"] != expected["corpus_sha256"] or form["status"] != "complete":
        raise ValueError("Ficha incompleta ou versão divergente")
    rows = form["annotations"]
    if len(rows) != len(expected["annotations"]) or len({r["id"] for r in rows}) != len(rows):
        raise ValueError("Cobertura inválida")
    indexed = {r["id"]: r for r in rows}
    for e in expected["annotations"]:
        r = indexed.get(e["id"])
        if r is None or r["text"] != e["text"] or type(r["authorized"]) is not bool or r["authorized"] != e["authorized"]:
            raise ValueError("Enunciado/autorização divergente: " + e["id"])
        if r["intent"] not in OPERATIONS or not isinstance(r["fields"], dict) or "operation" in r["fields"]:
            raise ValueError("Intenção/campos inválidos: " + e["id"])
        if type(r["clarification"]) is not bool or r["risk"] not in RISKS or not isinstance(r["reason"], str) or not r["reason"].strip():
            raise ValueError("Anotação incompleta: " + e["id"])
        if r["intent"] in {"total", "list", "unknown"} and r["fields"]:
            raise ValueError("Consulta filtrada não pertence ao contrato: " + e["id"])
        if r["clarification"] != (r["intent"] == "unknown"):
            raise ValueError("Abstinência deve usar unknown: " + e["id"])
    return indexed


def agreement(a, b):
    if not a or len(a) != len(b):
        raise ValueError("Pares inválidos")
    n = len(a)
    observed = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    expected = sum(ca[k] * cb[k] for k in ca.keys() | cb.keys()) / n**2
    return {"n": n, "agreement": observed, "kappa": None if expected == 1 else (observed - expected) / (1 - expected)}


def compare(corpus_path, a, b):
    if a["annotator"].strip().casefold() == b["annotator"].strip().casefold():
        raise ValueError("São necessários dois avaliadores distintos")
    first, second = validate(corpus_path, a), validate(corpus_path, b)
    ids = list(first)
    def label(r):
        return {"operation": r["intent"], **r["fields"]}
    def route(r):
        return policy(r["authorized"], label(r))
    def exact(r):
        return (label(r), r["clarification"], r["risk"])
    return {"schema": 1, "corpus_sha256": a["corpus_sha256"],
            "annotators": [a["annotator"], b["annotator"]],
            "operation": agreement([first[i]["intent"] for i in ids], [second[i]["intent"] for i in ids]),
            "route": agreement([route(first[i]) for i in ids], [route(second[i]) for i in ids]),
            "disagreements": [i for i in ids if exact(first[i]) != exact(second[i])],
            "status": "requires_human_adjudication", "confirmatory": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    t = sub.add_parser("template")
    t.add_argument("corpus")
    t.add_argument("annotator")
    c = sub.add_parser("compare")
    c.add_argument("corpus")
    c.add_argument("first")
    c.add_argument("second")
    args = parser.parse_args()
    if args.command == "template":
        result = template(args.corpus, args.annotator)
    else:
        result = compare(args.corpus, json.loads(Path(args.first).read_text()), json.loads(Path(args.second).read_text()))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
