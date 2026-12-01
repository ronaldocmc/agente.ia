"""Inventário conservador: níveis se referem ao escopo observado, não à tecnologia inteira."""
import argparse
import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEVELS = {"E0", "E1", "E2", "E3", "E4", "E5"}
MODES = {"ausente", "controlado", "sem_llm", "real", "nao_aplicavel"}

def classify(db, registry, root=ROOT):
    tech = {e["href"]: e for e in db["entities"] if e["type"] == "tecnologia" and e.get("href")}
    profiles = db["implantacao_custos"]["profiles"]
    records = {}
    for r in registry["registros"]:
        href = r["ficha"]
        if href in records or href not in tech:
            raise ValueError("Ficha duplicada ou desconhecida: " + href)
        if r["nivel"] not in LEVELS or r["inferencia"] not in MODES:
            raise ValueError("Classificação inválida: " + href)
        if not all(r.get(k) for k in ("escopo", "limite", "fonte")):
            raise ValueError("Proveniência incompleta: " + href)
        source = (root / r["fonte"]).resolve()
        if not source.is_relative_to(root.resolve()) or not source.is_file():
            raise ValueError("Fonte local inválida: " + href)
        if r["nivel"] in {"E2", "E3", "E4", "E5"} and not r.get("versao"):
            raise ValueError("Versão ausente: " + href)
        if r["inferencia"] == "real" and r["nivel"] in {"E0", "E1", "E2"}:
            raise ValueError("Inferência incompatível com nível: " + href)
        records[href] = r
    result = []
    for href, e in sorted(tech.items()):
        p = profiles[e["id"]]
        r = records.get(href, {})
        result.append({"id": e["id"], "ficha": href, "perfil": p.get("status", "Não confirmado"),
            "nivel": r.get("nivel", "E0"), "inferencia": r.get("inferencia", "ausente"),
            "versao": r.get("versao") or "", "escopo": r.get("escopo", "Inventariado; sem evidência classificada"),
            "limite": r.get("limite", "Revisar fontes e evidências existentes"), "fonte": r.get("fonte", "assets/base-semantica.json")})
    if len(result) != len(profiles):
        raise ValueError("Cobertura de perfis divergente")
    return result

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=ROOT / "auditoria" / "evidencias_v12_geradas")
    args = parser.parse_args()
    db = json.loads((ROOT / "assets/base-semantica.json").read_text(encoding="utf8"))
    registry = json.loads((ROOT / "auditoria/evidencias_v12.json").read_text(encoding="utf8"))
    rows = classify(db, registry)
    args.out.mkdir(parents=True, exist_ok=True)
    with (args.out / "matriz.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    summary = {"total": len(rows), "niveis": dict(Counter(r["nivel"] for r in rows)),
               "perfis_pendentes": sum(r["perfil"] == "Pendente de curadoria" for r in rows),
               "limite": "Classificação de evidência registrada; E0 não significa ausência de evidência externa."}
    (args.out / "resumo.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2)+"\n", encoding="utf8")
    print(json.dumps(summary, ensure_ascii=False))
if __name__ == "__main__":
    main()
