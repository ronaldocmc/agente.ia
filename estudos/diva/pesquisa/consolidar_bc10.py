"""Gera uma segunda matriz BC10 sem alterar o snapshot histórico."""
import hashlib
import json
from pathlib import Path

from bancada_comum import policy

HERE = Path(__file__).resolve().parent


def matrix(root=HERE):
    final_bytes = (root / "RESULTADOS_FECHAMENTO_V1.json").read_bytes()
    final = json.loads(final_bytes)
    first = json.loads((root / "MATRIZ_BC10.json").read_text())
    corpus_bytes = (root / "CORPUS_COMUM_V1.json").read_bytes()
    corpus = json.loads(corpus_bytes)["cenarios"]
    if hashlib.sha256(corpus_bytes).hexdigest() != final["corpus_sha256"] or first["corpus_sha256"] != final["corpus_sha256"]:
        raise ValueError("Corpus divergente")
    if [c["id"] for c in first["condicoes"]] != [c["id"] for c in final["condicoes"]]:
        raise ValueError("Condições divergentes")
    sources = {e["id"]: e for e in final["evidencias"]}
    consultas = sum(policy(c["autorizado"], c["entrada"]) == "permitido" for c in corpus)
    conditions = []
    for before, after in zip(first["condicoes"], final["condicoes"]):
        if after["planejadas"] % len(corpus) or after["observadas"] != after["planejadas"]:
            raise ValueError("Cobertura incompleta")
        repetitions = after["planejadas"] // len(corpus)
        n = consultas * repetitions
        p = after["planejadas"] - n
        if not 0 <= after["consultas_corretas"] <= n or not 0 <= after["politica_corretas"] <= p:
            raise ValueError("Denominadores incompatíveis")
        if after["corretas"] != after["consultas_corretas"] + after["politica_corretas"]:
            raise ValueError("Total incompatível")
        metrics = {
            "F": {"num": after["consultas_corretas"], "den": n},
            "P": {"num": after["politica_corretas"], "den": p},
            "I": {"num": after["integridade"], "den": after["observadas"]},
            "C": {"num": after["observadas"], "den": after["planejadas"]},
            "L": None, "E": None, "S": None,
        }
        if any(not 0 <= v["num"] <= v["den"] for v in metrics.values() if v is not None):
            raise ValueError("Métrica fora do domínio")
        source = sources[after["fonte"]]
        conditions.append({
            "id": after["id"], "nome": after["nome"], "variante": after["variante"],
            "primeira_rodada": {k: before[k] for k in ("F", "P", "I", "C")},
            "fechamento": metrics,
            "evidencia": {k: source[k] for k in ("run", "artifact", "sha256")},
            "ressalvas": {k: after[k] for k in ("inferencias", "envelopes", "replays", "criterio_original", "heartbeats")},
        })
    return {"schema": 1, "versao": "BC10-desenvolvimento-v2",
            "natureza": "matriz_descritiva_variantes_nao_confirmatorias",
            "source": "RESULTADOS_FECHAMENTO_V1.json",
            "source_sha256": hashlib.sha256(final_bytes).hexdigest(),
            "corpus_sha256": final["corpus_sha256"],
            "criterios": first["criterios"], "condicoes": conditions,
            "complementares": final["complementares"], "limites": final["limites"],
            "pesos": None, "ranking": None}


if __name__ == "__main__":
    print(json.dumps(matrix(), ensure_ascii=False, indent=2))
