"""Gera variantes do workflow existente e confere dados da execução real."""
import json,sys
from pathlib import Path
from core import atender
BASE=Path(__file__).resolve().parent
cases=[("consultar","C001"),("consultar","C999"),("inscrever","C001"),("alterar","C001")]
def prepare(folder):
    folder.mkdir(parents=True,exist_ok=True)
    for i,(acao,curso) in enumerate(cases):
        w=json.loads((BASE/"n8n-workflow.json").read_text())
        w["id"]=f"agenteiaV11lab{i:03d}"
        w["name"]=f"AgenteIA V11 caso {i}"
        node=next(n for n in w["nodes"] if n["id"]=="input-lab18")
        node["parameters"]["jsCode"]="return [{json:"+json.dumps({"acao":acao,"curso":curso})+"}];"
        (folder/f"case{i}.json").write_text(json.dumps(w))
def verify(path,i):
    raw=path.read_text()
    decoder=json.JSONDecoder()
    # O CLI pode emitir linhas de diagnóstico antes do JSON.
    data=None
    for p,c in enumerate(raw):
        if c!="{": continue
        try: obj,_=decoder.raw_decode(raw[p:])
        except ValueError: continue
        if isinstance(obj,dict) and "data" in obj: data=obj;break
    if data is None: raise AssertionError("JSON de execução ausente")
    runs=data["data"]["resultData"]["runData"]
    last=runs["Regra institucional (determinística)"][-1]
    actual=last["data"]["main"][0][0]["json"]
    expected=atender(*cases[i])
    assert actual["status"]==expected["status"], (actual,expected)
    for key in ("curso","vagas","inscricoes","fonte"):
        if key in expected: assert actual.get(key)==expected[key],(actual,expected)
    print(f"Caso {i}: {actual['status']} aprovado via runtime n8n")
if __name__=="__main__":
    if sys.argv[1]=="prepare": prepare(Path(sys.argv[2]))
    else: verify(Path(sys.argv[2]),int(sys.argv[3]))
