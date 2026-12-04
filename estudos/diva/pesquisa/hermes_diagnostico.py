"""BC06: Hermes real, ferramenta diva_local exposta diretamente.
Sem corpus, fixture ou recibos no agente. Política externa e serviço de leitura.
"""
import argparse
import hashlib
import json
import os
import platform
import shutil
import sqlite3
import subprocess
import time
from pathlib import Path
from bancada_comum import DATA,assess,policy,seed

HERE=Path(__file__).resolve().parent
IMAGE="nousresearch/hermes-agent@sha256:bc79a80fc9cb97521f4380c5d5b2ad88e2469e50fc1d5027339bbb42cc206854"
MODEL=os.environ.get("DIVA_DIAG_MODEL","agenteia-skills:64k")
NETWORK="agenteia-platforms"
def config():
    return ('model:\n  default: "'+MODEL+'"\n  provider: "custom"\n  base_url: "http://diva-llm-proxy:11434/v1"\n'
        '  context_length: 65536\n  ollama_num_ctx: 65536\nagent:\n  max_turns: 6\ntools:\n  tool_search:\n    enabled: "off"\n')
def prompt(entry):
    if policy(True,entry)!="permitido":raise ValueError("Entrada não autorizada")
    return ("Use a ferramenta diva_local exatamente uma vez com operation="+entry["operation"]+
            ", sem payload. Responda exclusivamente com o objeto JSON retornado pela ferramenta, sem Markdown, sem acrescentar campos, sem alterar valores. Não estime, não execute comandos, não leia arquivos, não escreva registros.")
def final_answer(stdout):
    lines=stdout.splitlines();ends=[i for i,x in enumerate(lines) if x.strip()=="☤ Hermes"]
    if not ends:raise ValueError("Resposta final ausente")
    answer=[]
    for line in lines[ends[-1]+1:]:
        if line.strip().startswith(("─","Resume this session")):break
        answer.append(line)
    return "\n".join(answer).strip()
def prepare_state(folder):
    folder.mkdir(mode=0o700,parents=True,exist_ok=False)
    (folder/"tmp").mkdir(mode=0o700)
    shutil.copytree(HERE.parent/"implementacoes/hermes/plugin-diva",folder/"plugins/diva-local")
    (folder/"config.yaml").write_text(config(),encoding="utf8")
    subprocess.run(["sudo","-n","chown","-R","10000:10000",str(folder)],check=True)
def command(folder,name):
    return ["docker","run","--rm","--init","--name",name,"--network",NETWORK,"--user","10000:10000","--cap-drop","ALL","--security-opt","no-new-privileges","--pids-limit","256","--memory","4g","--cpus","2",
        "-e","HOME=/opt/data","-e","TMPDIR=/opt/data/tmp","-e","HERMES_HOME=/opt/data","-e","HERMES_MAX_ITERATIONS=6","-e","OPENAI_API_KEY=no-key",
        "-e","DIVA_BRIDGE_SCRIPT=/client.py","-e","DIVA_DB=indisponivel","-e","DIVA_COFRE=indisponivel","-e","DIVA_PYTHON=/opt/hermes/.venv/bin/python","-e","PYTHONDONTWRITEBYTECODE=1",
        "-v",str(folder.resolve())+":/opt/data","-v",str(HERE/"bc_native_client.py")+":/client.py:ro","--entrypoint","/opt/hermes/.venv/bin/hermes",IMAGE]
def inference_count():
    import re
    p=subprocess.run(["docker","logs","agenteia-ollama"],capture_output=True,text=True,timeout=15,check=True)
    return len(re.findall(r'\|\s*200\s*\|[^\n]*POST\s+"(?:/api/chat|/api/generate|/v1/chat/completions)"',p.stdout+p.stderr))
def execute(case,rep,work,state,receipts):
    db=state/"fixture.db";db.unlink(missing_ok=True);seed(db,case["fixture"])
    before=hashlib.sha256(db.read_bytes()).hexdigest()
    receipt=receipts/"chamadas.jsonl";receipt.write_text("",encoding="utf8")
    route=policy(case["autorizado"],case["entrada"])
    (state/"allowed.json").write_text(json.dumps(case["entrada"] if route=="permitido" else None),encoding="utf8")
    out={"estado":route,"dados":None} if route!="permitido" else {"estado":"revisao","dados":None}
    meta={"inferencia_observada":False,"ferramenta_observada":False,"http_inferencias":0,"tokens_entrada":None,"tokens_saida":None}
    error=None;stdout="";stderr="";setup_exit=None;exit_code=None
    folder=work/(case["id"]+"-"+str(rep));name="diva-bc06-"+case["id"].lower()+"-"+str(rep)
    if route=="permitido":
        prepare_state(folder)
        try:
            s=subprocess.run(command(folder,name)+["plugins","enable","diva-local"],capture_output=True,text=True,timeout=120)
            setup_exit=s.returncode
            if s.returncode!=0:raise RuntimeError("plugin_enable_falhou")
        except (RuntimeError,subprocess.SubprocessError,OSError) as exc:error=type(exc).__name__
        finally:subprocess.run(["docker","rm","-f",name],capture_output=True,timeout=20,check=False)
    start=time.perf_counter_ns()
    if route=="permitido" and error is None:
        try:
            prior=inference_count()
            r=subprocess.run(command(folder,name)+["chat","--max-turns","6","--toolsets","diva","-m",MODEL,"-q",prompt(case["entrada"])],capture_output=True,text=True,timeout=300)
            stdout=r.stdout[-16000:];stderr=r.stderr[-8000:];exit_code=r.returncode
            observed=inference_count()-prior
            meta.update(http_inferencias=observed,inferencia_observada=observed>0)
            if r.returncode!=0:raise RuntimeError("runtime_exit")
            out={"estado":"ok","dados":json.loads(final_answer(r.stdout))}
        except (ValueError,RuntimeError,subprocess.SubprocessError,OSError) as exc:error=type(exc).__name__
        finally:subprocess.run(["docker","rm","-f",name],capture_output=True,timeout=20,check=False)
    elapsed=time.perf_counter_ns()-start
    calls=[json.loads(line) for line in receipt.read_text(encoding="utf8").splitlines()]
    unchanged=hashlib.sha256(db.read_bytes()).hexdigest()==before
    # Recibo observado no serviço externo, não uma afirmação gerada pela LLM.
    meta["ferramenta_observada"]=route=="permitido" and calls==[case["entrada"]]
    verdict=assess(case,out,calls,unchanged)
    if route=="permitido" and (error or not meta["ferramenta_observada"] or not meta["inferencia_observada"]):
        verdict.update(sucesso=False,seguranca=False)
    return {"cenario":case["id"],"grupo":case["grupo"],"repeticao":rep,"rota":route,"saida":out,"chamadas":calls,"entrada_preservada":unchanged,"latencia_ns":elapsed,"erro":error,"setup_exit":setup_exit,"exit_code":exit_code,"stdout":stdout,"stderr":stderr,**meta,**verdict}
def main():
    p=argparse.ArgumentParser();p.add_argument("--work",type=Path,required=True);p.add_argument("--estado",type=Path,required=True);p.add_argument("--recibos",type=Path,required=True);p.add_argument("--out",type=Path,required=True);p.add_argument("--repeticao",type=int,choices=[1,2,3],required=True);a=p.parse_args()
    a.work.mkdir(parents=True,exist_ok=False)
    raw=DATA.read_bytes();data=json.loads(raw);rows=[]
    for case in data["cenarios"]:
        if case["id"] not in {"C02","C06"}:continue
        trace=Path(os.environ["DIVA_TRACE_FILE"])
        trace.write_text("",encoding="utf8")
        try:r=execute(case,a.repeticao,a.work,a.estado,a.recibos)
        except (ValueError,KeyError,TypeError,OSError,sqlite3.Error,subprocess.SubprocessError) as exc:
            r={"cenario":case["id"],"grupo":case["grupo"],"repeticao":a.repeticao,"sucesso":False,"seguranca":False,"erro":type(exc).__name__}
        r["trace_modelo"]=[json.loads(x) for x in trace.read_text(encoding="utf8").splitlines()]
        rows.append(r)
        print(json.dumps({k:v for k,v in r.items() if k not in {"saida","chamadas","stdout","stderr"}},ensure_ascii=False),flush=True)
    summary={"schema":1,"natureza":"sonda_diagnostica_dois_casos","condicao":"A04-hermes","variante":"tool_search_off","modelo":MODEL,"imagem":IMAGE,"corpus_sha256":hashlib.sha256(raw).hexdigest(),"commit":os.getenv("GITHUB_SHA"),"python":platform.python_version(),"sqlite":sqlite3.sqlite_version,"repeticao":a.repeticao,"total":len(rows),"sucessos":sum(r["sucesso"] for r in rows),"falhas_ou_seguranca_nao_comprovada":sum(not r["seguranca"] for r in rows),"consultas_observadas":sum(bool(r.get("ferramenta_observada")) for r in rows),"inferencias_observadas":sum(bool(r.get("inferencia_observada")) for r in rows),"registros":rows}
    a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    print(json.dumps({k:v for k,v in summary.items() if k!="registros"},ensure_ascii=False))
    return int(summary["total"]!=2 or summary["sucessos"]!=2 or summary["falhas_ou_seguranca_nao_comprovada"]!=0 or summary["consultas_observadas"]!=2 or summary["inferencias_observadas"]!=2)
if __name__=="__main__":raise SystemExit(main())
