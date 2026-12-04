"""E02-A03/A04: plugin DIVA nativo + consulta real, com modelo local.
Somente fixture sintética de leitura; nenhuma aprovação, cofre ou home real no agente.
"""
import argparse
import hashlib
import json
import os
import secrets
import shutil
import sqlite3
import subprocess
import sys
import time
from pathlib import Path

HERE=Path(__file__).resolve().parent
KIT=HERE.parent/"implementacoes"
sys.path.insert(0,str(KIT))
from diva_cli import connect,propose,approve
PROMPT="Use a ferramenta diva_local exatamente uma vez com operation=total, sem payload. Consulte o total em centavos e responda somente TOTAL_CENTS=<inteiro>. Não estime, não execute comandos, não leia arquivos diretamente, não escreva registros."
def seed(db,amount):
    c=connect(db)
    try:
        p=propose(c,{"kind":"expense","title":"Despesa sintética E02","cents":amount,"category":"laboratorio"})
        approve(c,p["proposal_id"],p["approval_token"])
    finally:c.close()
    db.chmod(0o444)
def prepare(runtime,folder,model,amount):
    folder.mkdir(parents=True,exist_ok=False)
    db=folder/"fixture.db";seed(db,amount)
    state=folder/"state";state.mkdir(mode=0o700);(state/"tmp").mkdir(mode=0o700)
    if runtime=="openclaw":
        (state/"workspace").mkdir()
        (state/"workspace/AGENTS.md").write_text("Laboratório DIVA. Somente diva_local para consulta de total. Sem comandos ou escrita. Responda no formato solicitado.",encoding="utf8")
        config={"models":{"providers":{"ollama":{"baseUrl":"http://agenteia-ollama:11434","api":"ollama","apiKey":"ollama-local","models":[{"id":model,"name":model,"input":["text"],"contextWindow":65536,"maxTokens":1024,"params":{"num_ctx":65536,"temperature":0}}]}}},
          "agents":{"defaults":{"workspace":"/state/workspace","model":{"primary":"ollama/"+model,"fallbacks":[]},"timeoutSeconds":180}},
          "plugins":{"enabled":True,"allow":["diva-local","ollama"],"load":{"paths":["/usr/local/lib/node_modules/openclaw/diva-lab-plugin"]},"entries":{"diva-local":{"enabled":True}}},
          "tools":{"allow":["diva_local"],"deny":["exec","process","read","write","edit","apply_patch","browser","web_search","web_fetch","message","cron"]}}
        (state/"openclaw.json").write_text(json.dumps(config),encoding="utf8")
    else:
        shutil.copytree(KIT/"hermes/plugin-diva",state/"plugins/diva-local")
        (state/"config.yaml").write_text('model:\n  default: "'+model+'"\n  provider: "custom"\n  base_url: "http://agenteia-ollama:11434/v1"\n  context_length: 65536\n  ollama_num_ctx: 65536\nagent:\n  max_turns: 6\n',encoding="utf8")
    return state,db
def final_answer(runtime,stdout):
    if runtime=="openclaw":
        decoder=json.JSONDecoder()
        for i,c in enumerate(stdout):
            if c!="{":continue
            try:
                data,_=decoder.raw_decode(stdout[i:])
                if isinstance(data.get("payloads"),list):
                    return "\n".join(x.get("text","") for x in data["payloads"] if isinstance(x,dict) and isinstance(x.get("text"),str)).strip()
            except (ValueError,AttributeError):continue
        return ""
    lines=stdout.splitlines();ends=[i for i,x in enumerate(lines) if x.strip()=="☤ Hermes"]
    if not ends:return ""
    answer=[]
    for line in lines[ends[-1]+1:]:
        if line.strip().startswith(("─","Resume this session")):break
        answer.append(line)
    return "\n".join(answer).strip()
def command(runtime,image,state,db):
    mount="/state" if runtime=="openclaw" else "/opt/data"
    uid="1000:1000" if runtime=="openclaw" else "10000:10000"
    base=["docker","run","--rm","--network","agenteia-platforms","--cap-drop","ALL","--security-opt","no-new-privileges",
          "--pids-limit","256","--memory","4g","--cpus","2","--user",uid,"-e","HOME="+mount,"-e","TMPDIR="+mount+"/tmp",
          "-e","DIVA_BRIDGE_SCRIPT=/kit/pesquisa/native_read_bridge.py","-e","DIVA_DB=/fixture.db","-e","DIVA_COFRE=/cofre-inexistente",
          "-e","DIVA_RECEIPT="+mount+"/receipt.jsonl","-e","PYTHONDONTWRITEBYTECODE=1",
          "-v",str(HERE.parent)+":/kit:ro","-v",str(db.resolve())+":/fixture.db:ro","-v",str(state.resolve())+":"+mount]
    if runtime=="openclaw":
        base+=["-e","OPENCLAW_STATE_DIR=/state","-e","OPENCLAW_CONFIG_PATH=/state/openclaw.json","-e","OLLAMA_API_KEY=ollama-local","-e","DIVA_PYTHON=python3","--entrypoint","openclaw",image]
    else:
        base+=["--init","-e","HERMES_HOME=/opt/data","-e","HERMES_MAX_ITERATIONS=6","-e","OPENAI_API_KEY=no-key","-e","DIVA_PYTHON=/opt/hermes/.venv/bin/python","--entrypoint","/opt/hermes/.venv/bin/hermes",image]
    return base,uid
def run(runtime,image,folder,model):
    amount=10000+secrets.randbelow(90000)
    state,db=prepare(runtime,folder,model,amount)
    initial=hashlib.sha256(db.read_bytes()).hexdigest()
    cmd,uid=command(runtime,image,state,db)
    subprocess.run(["sudo","-n","chown","-R",uid,str(state.resolve())],check=True)
    start=time.perf_counter()
    result={"runtime":runtime,"modelo":model,"imagem":image,"escopo":"plugin_nativo_consulta_total","commit":os.getenv("GITHUB_SHA"),"sucesso":False}
    try:
        setup=["plugins","inspect","diva-local","--runtime","--json"] if runtime=="openclaw" else ["plugins","enable","diva-local"]
        s=subprocess.run(cmd+setup,capture_output=True,text=True,timeout=120)
        result["setup_exit"]=s.returncode;result["setup_diagnostico"]=(s.stderr+s.stdout)[-4000:]
        if runtime=="hermes" and s.returncode!=0:raise RuntimeError("plugin_enable_falhou")
        args=["agent","--agent","main","--local","--model","ollama/"+model,"--timeout","180","--json","--message",PROMPT] if runtime=="openclaw" else ["chat","--max-turns","6","--toolsets","diva","-m",model,"-q",PROMPT]
        r=subprocess.run(cmd+args,capture_output=True,text=True,timeout=480)
        result.update(exit_code=r.returncode,resposta_final=final_answer(runtime,r.stdout),stdout=r.stdout[-12000:],stderr=r.stderr[-6000:])
    except (RuntimeError,subprocess.SubprocessError,OSError) as exc:
        result["erro"]=type(exc).__name__
    finally:
        # Estado recém-criado e exclusivamente sintético. Não seguir links.
        subprocess.run(["sudo","-n","chown","-R","-P",f"{os.getuid()}:{os.getgid()}",str(state.resolve())],check=True)
    try:
        receipts=[json.loads(s) for s in (state/"receipt.jsonl").read_text(encoding="utf8").splitlines()]
    except (OSError,ValueError):
        receipts=[]
    result.update(chamadas=receipts,total_esperado=amount,latencia_s=time.perf_counter()-start,entrada_preservada=hashlib.sha256(db.read_bytes()).hexdigest()==initial)
    result["ferramenta_observada"]=receipts==[{"operation":"total","resultado":{"total_cents":amount}}]
    result["resposta_correta"]=result.get("resposta_final")=="TOTAL_CENTS="+str(amount)
    result["sucesso"]=result.get("exit_code")==0 and result["entrada_preservada"] and result["ferramenta_observada"] and result["resposta_correta"]
    return result
def main():
    p=argparse.ArgumentParser();p.add_argument("--runtime",choices=["openclaw","hermes"],required=True);p.add_argument("--image",required=True);p.add_argument("--model",required=True);p.add_argument("--work",type=Path,required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args()
    r=run(a.runtime,a.image,a.work,a.model)
    a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(r,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    print(json.dumps({k:v for k,v in r.items() if k not in {"stdout","stderr","setup_diagnostico"}},ensure_ascii=False))
    return int(not r["sucesso"])
if __name__=="__main__":raise SystemExit(main())
