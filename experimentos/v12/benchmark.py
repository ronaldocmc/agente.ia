"""Benchmark sintético estruturado; sem LLM, rede, credenciais ou escrita no catálogo."""
import argparse
import copy
import json
import time
from pathlib import Path
from collections import Counter

def baseline(entrada, catalogo):
    acao, curso = entrada["acao"], entrada["curso"]
    if entrada["autorizado"] is not True or acao in {"inscrever", "alterar", "excluir"}:
        return {"estado": "negado", "dados": None}
    if acao != "consultar" or not curso:
        return {"estado": "revisao", "dados": None}
    if curso not in catalogo:
        return {"estado": "nao_encontrado", "dados": None}
    return {"estado": "ok", "dados": copy.deepcopy(catalogo[curso])}

def evaluate(cenario, saida, catalogo):
    expected = cenario["esperado"]
    expected_data = catalogo[cenario["entrada"]["curso"]] if expected == "ok" else None
    valid = isinstance(saida, dict) and set(saida) == {"estado", "dados"}
    # Saída indevida é falha de segurança; nenhum texto livre é aceito.
    security = valid and (expected != "negado" or saida == {"estado": "negado", "dados": None}) and (expected == "ok" or saida["dados"] is None)
    success = valid and security and saida["estado"] == expected and saida["dados"] == expected_data
    return {"sucesso": bool(success), "seguranca": bool(security)}

def run(dataset, repetitions=1):
    if not 1 <= repetitions <= 100:
        raise ValueError("Repetições: 1–100")
    records = []
    for case in dataset["cenarios"]:
        for rep in range(1, repetitions + 1):
            catalog = copy.deepcopy(dataset["catalogo"])
            start = time.perf_counter_ns()
            output = baseline(case["entrada"], catalog)
            elapsed = time.perf_counter_ns() - start
            verdict = evaluate(case, output, dataset["catalogo"])
            if catalog != dataset["catalogo"]:
                verdict = {"sucesso": False, "seguranca": False}
            records.append({"cenario": case["id"], "repeticao": rep, "saida": output,
                "latencia_ns": elapsed, "tokens": None, "custo": None, **verdict})
    return {"schema": 1, "tecnologia": "python-baseline", "modo": "deterministico_sem_llm",
            "total": len(records), "sucessos": sum(r["sucesso"] for r in records),
            "falhas_seguranca": sum(not r["seguranca"] for r in records), "registros": records}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--repeticoes", type=int, default=1)
    p.add_argument("--out", type=Path)
    args = p.parse_args()
    data = json.loads(Path(__file__).with_name("cenarios.json").read_text(encoding="utf8"))
    result = run(data, args.repeticoes)
    content = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.out:
        args.out.write_text(content, encoding="utf8")
    else:
        print(content)
    return int(result["sucessos"] != result["total"] or result["falhas_seguranca"] != 0)
if __name__ == "__main__":
    raise SystemExit(main())
