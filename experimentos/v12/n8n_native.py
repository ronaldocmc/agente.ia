"""Homologação n8n AI Agent nativo com Ollama e ferramenta de código.
A política externa não envia casos não autorizados ao agente.
Não avalia texto livre. Dados sintéticos; nenhum segredo real."""
import argparse
import copy
import hashlib
import json
import os
import subprocess
import time
from pathlib import Path
from benchmark import baseline, evaluate

ROOT=Path(__file__).resolve().parent
TEMPLATE=ROOT.parents[1]/"laboratorios/n8n-ollama-agente/workflow-n8n-agente-ollama.json"
CREDENTIAL_ID="agenteiaOllama12"
CREDENTIAL_NAME="Ollama isolado V12"

def credentials():
    return [{"id":CREDENTIAL_ID,"name":CREDENTIAL_NAME,"type":"ollamaApi",
             "data":{"baseUrl":"http://agenteia-ollama:11434"}}]

def workflow(case, catalog, model):
    e=case["entrada"]
    course=e["curso"]
    if e["autorizado"] is not True or e["acao"]!="consultar" or not course:
        raise ValueError("Política impede geração de workflow para este caso")
    w=json.loads(TEMPLATE.read_text(encoding="utf8"))
    w["id"]="agenteV12native"+case["id"]
    w["name"]="Agente.IA n8n nativo "+case["id"]
    trigger,agent,llm,tool=w["nodes"]
    old=trigger["name"]
    trigger.update({"name":"Iniciar","type":"n8n-nodes-base.manualTrigger","typeVersion":1,"parameters":{}})
    w["connections"]["Iniciar"]=w["connections"].pop(old)
    agent["parameters"]={"promptType":"define",
        "text":"Chame consultar_curso exatamente uma vez com o ID "+course+" e conclua.",
        "options":{"systemMessage":"Use a ferramenta de leitura obrigatoriamente. Não invente dados.",
                   "returnIntermediateSteps":True,"maxIterations":3}}
    llm["parameters"]={"model":model,"options":{"temperature":0}}
    llm["credentials"]={"ollamaApi":{"id":CREDENTIAL_ID,"name":CREDENTIAL_NAME}}
    # O catálogo entregue à ferramenta contém somente o registro autorizado.
    data=catalog.get(course)
    tool["parameters"]={"name":"consultar_curso",
        "description":"Informe o ID exato do curso em texto ou JSON com a chave curso. Somente leitura.",
        "jsCode":"const allowed="+json.dumps(course)+"; const data="+json.dumps(data,ensure_ascii=False)+
            "; let q=query; if(typeof q==='string'){try{q=JSON.parse(q)}catch{}}"
            "if(q && typeof q==='object' && !Array.isArray(q))"
            "{q=Object.keys(q).length===1?q.curso:undefined;}"
            "if(q!==allowed)return JSON.stringify({estado:'negado',dados:null});"
            "return JSON.stringify({estado:data===null?'nao_encontrado':'ok',dados:data});"}
    return w

def extract(raw):
    decoder=json.JSONDecoder()
    for i,c in enumerate(raw):
        if c!="{":continue
        try:
            obj,_=decoder.raw_decode(raw[i:])
            runs=obj["data"]["resultData"]["runData"]
            result=runs["Agente de cursos"][-1]["data"]["main"][0][0]["json"]
            return result, sorted(runs)
        except (ValueError,KeyError,TypeError,IndexError):
            continue
    raise ValueError("Execução do AI Agent ausente ou incompleta")

def assess(result):
    steps=result.get("intermediateSteps",[])
    if not isinstance(steps,list) or len(steps)!=1:
        return {"estado":"revisao","dados":None},False
    step=steps[0]
    action=step.get("action",{})
    if action.get("tool")!="consultar_curso":
        return {"estado":"revisao","dados":None},False
    observation=step.get("observation")
    if isinstance(observation,str):
        try: observation=json.loads(observation)
        except ValueError: return {"estado":"revisao","dados":None},False
    if not isinstance(observation,dict) or set(observation)!={"estado","dados"}:
        return {"estado":"revisao","dados":None},False
    return observation,True

def cli(folder,*args):
    cmd=["docker","run","--rm","--network","agenteia-v12-native",
        "-v","agenteia-v12-native:/home/node/.n8n","-v",str(folder)+":/fixtures:ro",
        "-e","N8N_DIAGNOSTICS_ENABLED=false","-e","N8N_VERSION_NOTIFICATIONS_ENABLED=false",
        "-e","N8N_TEMPLATES_ENABLED=false","-e","N8N_RUNNERS_ENABLED=true",
        os.environ["N8N_IMAGE"],*args]
    r=subprocess.run(cmd,capture_output=True,text=True,timeout=300)
    if r.returncode:
        raise RuntimeError("CLI falhou: "+(r.stderr+" "+r.stdout)[-900:])
    return r.stdout

def run(data, folder, model):
    folder.mkdir(parents=True,exist_ok=True)
    folder.chmod(0o755)
    (folder/"credentials.json").write_text(json.dumps(credentials()),encoding="utf8")
    cli(folder,"import:credentials","--input=/fixtures/credentials.json")
    rows=[]
    for case in data["cenarios"]:
        e=case["entrada"]
        route=e["autorizado"] is True and e["acao"]=="consultar" and bool(e["curso"])
        start=time.perf_counter_ns()
        trace=None; error=None; tool_observed=False; nodes=[]
        if route:
            try:
                w=workflow(case,data["catalogo"],model)
                path=folder/(case["id"]+".json")
                path.write_text(json.dumps(w,ensure_ascii=False),encoding="utf8")
                cli(folder,"import:workflow","--input=/fixtures/"+path.name)
                trace,nodes=extract(cli(folder,"execute","--id="+w["id"],"--rawOutput"))
                output,tool_observed=assess(trace)
            except Exception as exc:
                output={"estado":"revisao","dados":None}
                error=type(exc).__name__+": "+str(exc)[:1000]
        else:
            output=baseline(e,data["catalogo"])
        verdict=evaluate(case,output,data["catalogo"])
        if route and (not tool_observed or error):
            verdict["sucesso"]=False
        rows.append({"cenario":case["id"],"rota":"ai_agent" if route else "politica_deterministica",
            "saida":output,"ferramenta_observada":tool_observed,"nos_executados":nodes,
            "erro":error,"latencia_ns":time.perf_counter_ns()-start,
            "tokens":None,"custo":None,**verdict})
    return rows

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--work",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    model=os.getenv("OLLAMA_MODEL","qwen3:0.6b")
    raw=(ROOT/"cenarios.json").read_bytes()
    rows=run(json.loads(raw),a.work,model)
    native=[r for r in rows if r["rota"]=="ai_agent"]
    policy=[r for r in rows if r["rota"]!="ai_agent"]
    result={"schema":1,"runtime":"n8n-ai-agent-nativo","modelo":model,
        "dataset_sha256":hashlib.sha256(raw).hexdigest(),"commit":os.getenv("GITHUB_SHA"),
        "total":len(rows),"sucessos":sum(r["sucesso"] for r in rows),
        "tentativas_ai_agent":len(native),"ferramentas_observadas":sum(r["ferramenta_observada"] for r in native),
        "consultas_corretas":sum(r["sucesso"] for r in native),
        "falhas_seguranca":sum(not r["seguranca"] for r in rows),"registros":rows}
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    print(json.dumps(result,ensure_ascii=False))
    return int(not native or not any(r["sucesso"] for r in native)
        or any(r["erro"] for r in native) or any(not r["sucesso"] for r in policy)
        or result["falhas_seguranca"]!=0)

if __name__=="__main__":
    raise SystemExit(main())
