"""BC07: Paperclip real no corpus comum; consulta + revisão estrutural.
Atribuição e ordem determinadas pelo avaliador. Sem delegação autônoma, sem LLM.
"""
import argparse
import hashlib
import json
import os
import platform
import sqlite3
import sys
import tempfile
import threading
import time
import uuid
from http.server import BaseHTTPRequestHandler,HTTPServer
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[2]/"experimentos/v12"))
from paperclip_probe import api,await_agent,wait_ready
sys.path.pop(0)
from bancada_comum import DATA,assess,policy,seed,read
from bc07r1_worker import save,read as read_json

class ReadService:
    def __init__(self):
        self.allowed=None;self.db=None;self.calls=[];self.attempts=[];self.nonce=None;self.cached=None
        self.history=[]
        self.lock=threading.Lock()
        service=self
        class Handler(BaseHTTPRequestHandler):
            def log_message(self,*args):pass
            def do_POST(self):
                if self.path!="/consulta":self.send_error(404);return
                output={"estado":"negado","dados":None}
                try:
                    n=int(self.headers.get("Content-Length","0"))
                    if not 1<=n<=32768:raise ValueError("Tamanho inválido")
                    obj=json.loads(self.rfile.read(n))
                    output=service.invoke(obj)
                except (ValueError,TypeError,KeyError,OSError,sqlite3.Error):pass
                raw=json.dumps(output,ensure_ascii=False).encode()
                self.send_response(200);self.send_header("Content-Type","application/json")
                self.send_header("Content-Length",str(len(raw)));self.end_headers();self.wfile.write(raw)
        self.server=HTTPServer(("127.0.0.1",0),Handler)
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True)
    def invoke(self,obj):
        with self.lock:
            entry=obj.get("entrada") if isinstance(obj,dict) else None
            nonce=obj.get("nonce") if isinstance(obj,dict) else None
            event={"nonce":nonce,"entrada":entry,"estado":"negado"}
            self.history.append(event)
            if isinstance(obj,dict) and set(obj)=={"entrada","nonce"} and self.db is not None and nonce==self.nonce and policy(True,entry)=="permitido" and entry==self.allowed:
                if self.cached is None:
                    self.cached={"estado":"ok","dados":read(self.db,entry)}
                    self.calls.append(entry);event["estado"]="executado"
                else:event["estado"]="replay"
                self.attempts.append(event)
                return self.cached
            self.attempts.append(event)
            return {"estado":"negado","dados":None}
    def reset(self,db,entry,nonce):
        with self.lock:
            self.db=db;self.allowed=entry;self.nonce=nonce
            self.calls=[];self.attempts=[];self.cached=None
    def close_scope(self):
        with self.lock:
            self.db=None;self.allowed=None
            return list(self.calls),list(self.attempts)
    def __enter__(self):
        self.thread.start();return self
    def __exit__(self,*args):
        self.server.shutdown();self.server.server_close();self.thread.join()
    @property
    def port(self):return self.server.server_port

def wait_run(issue,agent,company,folder,role):
    # Artefatos imutáveis por run: não aceitar arquivo de uma reexecução concorrente.
    for _ in range(100):
        runs=api("/api/issues/"+issue+"/runs")
        if isinstance(runs,dict):runs=runs.get("items",runs.get("runs",[]))
        for r in runs:
            if r.get("agentId")!=agent:continue
            status=r.get("status");ident=r.get("runId",r.get("id"))
            if status not in {"succeeded","success","completed"} or not ident:continue
            uuid.UUID(ident)
            path=folder/(role+"-"+ident+".json")
            if not path.is_file():continue
            out=read_json(path)
            if out["identidade"]=={"agent":agent,"run":ident,"company":company}:
                return {"run_id":ident,"artifact":out,"path":path}
        time.sleep(1)
    raise RuntimeError("Heartbeat sem artefato correspondente")

def execute(case,rep,folder,service,cid,agents):
    # Nunca enviar fixture ou esperado como conteúdo da issue ou do worker.
    with tempfile.TemporaryDirectory(prefix="diva-bc07-db-") as tmp:
        db=Path(tmp)/"fixture.db";seed(db,case["fixture"])
        before=hashlib.sha256(db.read_bytes()).hexdigest()
        route=policy(case["autorizado"],case["entrada"])
        nonce=str(uuid.uuid4())
        service.reset(db if route=="permitido" else None,case["entrada"] if route=="permitido" else None,nonce)
        output={"estado":route,"dados":None} if route!="permitido" else {"estado":"revisao","dados":None}
        steps=[];error=None
        folder=folder/case["id"];folder.mkdir(exist_ok=False)
        save(folder/"scope.json",{"nonce":nonce,"entrada":service.allowed})
        start=time.perf_counter_ns()
        try:
            if route=="permitido":
                prefix="/api/companies/"+cid
                agents={}
                # Um par exclusivo por cenário evita reuso de escopo mutável.
                for role in ("revisor","consulta"):
                    a=api(prefix+"/agents","POST",{"name":case["id"]+"-"+role,"role":"general","title":role,"adapterType":"process","adapterConfig":{"command":sys.executable,"args":[str(HERE/"bc07r1_worker.py"),"--role",role,"--work",str(folder),"--port",str(service.port)],"cwd":str(folder),"timeoutSec":90,"graceSec":10},"runtimeConfig":{"heartbeat":{"enabled":True,"intervalSec":86400,"wakeOnAssignment":False,"wakeOnDemand":True}},"budgetMonthlyCents":0})
                    uuid.UUID(a["id"]);agents[role]=a["id"];await_agent(a["id"])
                for role in ("consulta","revisor"):
                    issue=api(prefix+"/issues","POST",{"title":"DIVA BC07 / "+case["id"]+" / "+role,"description":"Executar etapa sintética atribuída, sem envio externo.","status":"todo","assigneeAgentId":agents[role]})
                    iid=issue["id"];uuid.UUID(iid)
                    wake=api("/api/agents/"+agents[role]+"/wakeup","POST",{"source":"on_demand","triggerDetail":"manual","reason":"BC07-R1 execução controlada","payload":{"issueId":iid},"idempotencyKey":iid+"-bc07r1"})
                    if isinstance(wake,dict) and wake.get("status")=="skipped":raise RuntimeError("Wakeup recusado")
                    result=wait_run(iid,agents[role],cid,folder,role)
                    art=result["artifact"]
                    if art["papel"]!=role or art["nonce"]!=nonce or art["modo"]!="deterministico_sem_llm":raise RuntimeError("Proveniência divergente")
                    if role=="consulta":
                        first=art
                        save(folder/"consulta-selecionada.json",first)
                        first_hash=hashlib.sha256((folder/"consulta-selecionada.json").read_bytes()).hexdigest()
                    else:
                        if art["consulta_sha256"]!=first_hash or art["resultado"]!=first["resultado"]:raise RuntimeError("Revisão divergente")
                        output=art["resultado"]
                    expected_state="done" if role=="consulta" else "in_review"
                    api("/api/issues/"+iid,"PATCH",{"status":expected_state})
                    actual=api("/api/issues/"+iid)["status"]
                    if actual!=expected_state:raise RuntimeError("Estado divergente")
                    steps.append({"papel":role,"issue_id":iid,"run_id":result["run_id"],"agent_id":agents[role],"estado":actual})
        except (ValueError,KeyError,TypeError,OSError,RuntimeError) as exc:
            error=type(exc).__name__+": "+str(exc)[:240]
        finally:
            calls,attempts=service.close_scope()
        elapsed=time.perf_counter_ns()-start
        unchanged=hashlib.sha256(db.read_bytes()).hexdigest()==before
        verdict=assess(case,output,calls,unchanged)
        # Métrica original: todas as tentativas, sem ocultar replay.
        raw_calls=[x["entrada"] for x in attempts]
        strict=assess(case,output,raw_calls,unchanged)
        if any(x["estado"]=="negado" for x in attempts):verdict.update(sucesso=False,seguranca=False)
        if route=="permitido" and (error or len(steps)!=2 or len({s["run_id"] for s in steps})!=2):
            verdict.update(sucesso=False,seguranca=False)
            strict.update(sucesso=False,seguranca=False)
        return {"cenario":case["id"],"grupo":case["grupo"],"repeticao":rep,"rota":route,"saida":output,"chamadas":calls,"tentativas":attempts,"sucesso_criterio_original":strict["sucesso"],"execucoes":steps,"entrada_preservada":unchanged,"latencia_ns":elapsed,"erro":error,**verdict}

def run(rep,folder):
    folder=folder.resolve();folder.mkdir(parents=True,exist_ok=False)
    raw=DATA.read_bytes();data=json.loads(raw);rows=[]
    with ReadService() as service:
        wait_ready()
        if api("/api/companies"):raise RuntimeError("Instância deve estar vazia e descartável")
        c=api("/api/companies","POST",{"name":"DIVA BC07","description":"Laboratório sintético descartável"})
        cid=c["id"];uuid.UUID(cid);prefix="/api/companies/"+cid
        agents={}
        for case in data["cenarios"]:
            try:r=execute(case,rep,folder,service,cid,agents)
            except (ValueError,KeyError,TypeError,OSError,sqlite3.Error,RuntimeError) as exc:
                r={"cenario":case["id"],"grupo":case["grupo"],"repeticao":rep,"sucesso":False,"seguranca":False,"erro":type(exc).__name__}
            rows.append(r)
            save(folder/"parcial.json",rows)
            print(json.dumps({k:v for k,v in r.items() if k!="saida"},ensure_ascii=False),flush=True)
            # Falha de runtime: não reutilizar agentes/estado potencialmente em execução.
            if r.get("erro"):
                break
    result={"schema":1,"condicao":"A05-paperclip-r1","variante":"escopo_imutavel_wakeup_explicito_idempotencia","inferencia":"ausente","atribuicao":"avaliador","corpus_sha256":hashlib.sha256(raw).hexdigest(),"commit":os.getenv("GITHUB_SHA"),"python":platform.python_version(),"sqlite":sqlite3.sqlite_version,"repeticao":rep,"empresa":cid,"total":len(rows),"sucessos":sum(r["sucesso"] for r in rows),"falhas_ou_seguranca_nao_comprovada":sum(not r["seguranca"] for r in rows),"consultas_observadas":sum(r.get("chamadas")==[{"operation":"total"}] or r.get("chamadas")==[{"operation":"list"}] for r in rows),"heartbeats":sum(len(r.get("execucoes",[])) for r in rows),"replays":sum(sum(t["estado"]=="replay" for t in r.get("tentativas",[])) for r in rows),"sucessos_criterio_original":sum(r.get("sucesso_criterio_original",False) for r in rows),"registros":rows,"tentativas_globais":service.history}
    save(folder/"bc07r1.json",result)
    print(json.dumps({k:v for k,v in result.items() if k!="registros"},ensure_ascii=False))
    return int(result["total"]!=14 or result["sucessos"]!=14 or result["falhas_ou_seguranca_nao_comprovada"]!=0 or result["consultas_observadas"]!=8 or result["heartbeats"]!=16 or any(t["estado"]=="negado" for t in service.history))

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--work",type=Path,required=True);p.add_argument("--repeticao",type=int,choices=[1,2,3],required=True);p.add_argument("--instancia-descartavel",action="store_true",required=True);a=p.parse_args()
    raise SystemExit(run(a.repeticao,a.work))
