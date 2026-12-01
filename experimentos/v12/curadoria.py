"""Fila de curadoria: usa perfis existentes; não inventa fatos ou promove nível."""
import csv
import json
import argparse
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
def queue(db):
    profiles=db["implantacao_custos"]["profiles"]
    return [{"id":e["id"],"ficha":e.get("href",""),"estado":"revisao_pendente",
        "proxima_acao":"Revisar documentação oficial, condições de implantação, licença e evidências",
        "fonte_revisada":"","data_revisao":"","revisor":""}
        for e in db["entities"] if e["type"]=="tecnologia" and profiles[e["id"]].get("status")=="Pendente de curadoria"]
def main():
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,required=True);a=p.parse_args()
    rows=queue(json.loads((ROOT/"assets/base-semantica.json").read_text(encoding="utf8")))
    a.out.parent.mkdir(parents=True,exist_ok=True)
    with a.out.open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=["id","ficha","estado","proxima_acao","fonte_revisada","data_revisao","revisor"])
        w.writeheader();w.writerows(rows)
    print("Perfis pendentes:",len(rows))
if __name__=="__main__":main()
