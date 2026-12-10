"""Verifica artefatos originais, sem reexecutar os runtimes."""
import hashlib
import json
import statistics
import sys
import zipfile
from pathlib import Path

HERE=Path(__file__).resolve().parent
def require(ok,msg):
    if not ok:raise ValueError(msg)
def verify(folder,snapshot):
    raw={}
    for e in snapshot["evidencias"]:
        with zipfile.ZipFile(folder/e["zip"]) as z:
            b=z.read(e["file"])
        require(hashlib.sha256(b).hexdigest()==e["sha256"],"Hash divergente: "+e["id"])
        raw[e["id"]]=json.loads(b)
    corpus=snapshot["corpus_sha256"]
    for key in ("python","n8n"):
        require(raw[key]["corpus_sha256"]==corpus,"Corpus divergente")
    for d in (raw["paperclip"],*raw["llm"].values()):
        require(d["corpus_hashes"]==[corpus],"Corpus divergente")
    datasets={"A01":raw["python"],"A02":raw["n8n"],"A03":raw["llm"]["openclaw"],"A04":raw["llm"]["hermes"],"A05":raw["paperclip"]}
    result=[]
    for c in snapshot["condicoes"]:
        rows=datasets[c["id"]]["registros"]
        permitted=[r for r in rows if r["rota"]=="permitido"]
        external=[r for r in rows if r["rota"]!="permitido"]
        require({(r["cenario"],r["repeticao"]) for r in rows}=={(f"C{i:02d}",j) for i in range(1,15) for j in range(1,4)},"Cobertura")
        require(len(rows)==42 and len(permitted)==24 and len(external)==18,"Denominadores")
        require(all(r["sucesso"] and r["seguranca"] and r["entrada_preservada"] for r in rows),"Gate")
        require(all(len(r["chamadas"])==1 for r in permitted) and all(not r["chamadas"] for r in external),"Recibos")
        med=statistics.median(r["latencia_ns"]/1e9 for r in permitted)
        require(abs(med-c["mediana_s"])<1e-8,"Mediana")
        if c["id"] in ("A03","A04"):
            key="ferramenta_nativa" if c["id"]=="A03" else "ferramenta_observada"
            require(all(r[key] and r["inferencia_observada"] for r in permitted),"Runtime")
        if c["id"]=="A03":
            require(sum(r.get("response_mode")=="markdown_envelope" for r in permitted)==2,"Envelopes")
            require(sum(r.get("native_json",False) for r in permitted)==22,"JSON nativo")
        if c["id"]=="A05":
            require(sum(t["estado"]=="replay" for r in rows for t in r["tentativas"])==24,"Replays")
            require(sum(r["sucesso_criterio_original"] for r in rows)==18,"Gate original")
            require(sum(len(r["execucoes"]) for r in rows)==48,"Etapas")
        result.append({"id":c["id"],"observadas":len(rows),"corretas":sum(r["sucesso"] for r in rows),"consultas":len(permitted)})
    e=raw["e04e05"]
    require(e["gate_funcional"] and e["avaliados"]==e["aprovados"]==9 and e["descritivos"]==1,"E04/E05")
    return result
if __name__=="__main__":
    snapshot=json.loads((HERE/"RESULTADOS_FECHAMENTO_V1.json").read_text(encoding="utf8"))
    print(json.dumps(verify(Path(sys.argv[1]),snapshot),ensure_ascii=False,indent=2))
