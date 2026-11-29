"""Complementa a base histórica com entidades e relações do registro central.
Não substitui evidências, capacidades ou classificações existentes.
"""
import json,unicodedata,re,argparse
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def read_js(path): return json.loads(path.read_text(encoding="utf-8").split("=",1)[1].strip().rstrip(";"))
def main():
    p=argparse.ArgumentParser();p.add_argument("--check",action="store_true");a=p.parse_args()
    registry=json.loads((ROOT/"knowledge/registry.json").read_text(encoding="utf-8"))
    g=registry["graph"]; path=ROOT/"assets/base-semantica.js"; db=read_js(path)
    ids={e["id"] for e in db["entities"]}; assert len(ids)==len(db["entities"])
    before=(len(ids),len(db["relations"]))
    for n in g["nodes"]:
        if n["id"] not in ids:
            db["entities"].append({"id":n["id"],"type":n["kind"],"label":n["label"],"href":n.get("href",""),"area":n.get("cat","Integração do grafo")})
            ids.add(n["id"])
    key=lambda e:(e["source"],e["target"],e["type"])
    seen={key(e) for e in db["relations"]}
    for e in g["edges"]:
        if not e.get("relation"): continue
        label=unicodedata.normalize("NFD",e["relation"])
        label=re.sub(r"\s+","_","".join(c for c in label if not unicodedata.combining(c)))
        r={"source":e["source"],"target":e["target"],"type":label,"provenance":"knowledge/registry.json","status":"curadoria_didatica"}
        if key(r) not in seen: db["relations"].append(r);seen.add(key(r))
    assert all(r["source"] in ids and r["target"] in ids for r in db["relations"])
    db["scope"]="Base histórica preservada e complementada pelo registro central do grafo. Relações didáticas não comprovam compatibilidade ou execução experimental."
    after=(len(ids),len(db["relations"]))
    if a.check: assert before==after,"Base semântica desatualizada"
    else:
        path.write_text("window.AGENTEIA_SEMANTICA="+json.dumps(db,ensure_ascii=False,separators=(",",":"))+";\n",encoding="utf-8")
        (ROOT/"assets/base-semantica.json").write_text(json.dumps(db,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"Entidades: {after[0]}; relações: {after[1]}")
if __name__=="__main__": main()
