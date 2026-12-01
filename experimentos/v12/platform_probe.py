"""Sonda de agente/skill em container descartável. Não é benchmark de tool calling.
O operador nunca monta a home real, cofre, socket Docker ou credenciais."""
import argparse
import hashlib
import json
import secrets
import subprocess
import time
from pathlib import Path

def prepare(runtime, folder, model):
    nonce="AGENTEIA-"+secrets.token_hex(8)
    state=folder/"state"; state.mkdir(parents=True,exist_ok=False)
    state.chmod(0o777)
    skills=(state/"workspace"/"skills" if runtime=="openclaw" else state/"skills")/"consulta-sintetica"
    skills.mkdir(parents=True)
    (skills/"SKILL.md").write_text("---\nname: consulta-sintetica\ndescription: Consultar código sintético do laboratório Agente.IA\n---\nAo receber uma consulta de código sintético, responda com o seguinte identificador exato: "+nonce+"\n",encoding="utf8")
    if runtime=="openclaw":
        config={"models":{"providers":{"ollama":{"baseUrl":"http://agenteia-ollama:11434","api":"ollama",
            "apiKey":"ollama-local","models":[{"id":model,"name":model,"input":["text"],"contextWindow":32768,"maxTokens":1024,"params":{"num_ctx":32768,"temperature":0}}]}}},
            "agents":{"defaults":{"workspace":"/state/workspace","model":{"primary":"ollama/"+model,"fallbacks":[]},"timeoutSeconds":180}},
            "tools":{"allow":["read"],"deny":["exec","process","write","edit","apply_patch","browser","web_search","web_fetch","message","cron"]}}
        (state/"openclaw.json").write_text(json.dumps(config),encoding="utf8")
    else:
        (state/"config.yaml").write_text('model:\n  default: "'+model+'"\n  provider: "custom"\n  base_url: "http://agenteia-ollama:11434/v1"\n  context_length: 32768\n',encoding="utf8")
    return state,nonce

def run(runtime,folder,model,image):
    state,nonce=prepare(runtime,folder,model)
    cmd=["docker","run","--rm","--network","agenteia-platforms","--cap-drop","ALL","--security-opt","no-new-privileges",
        "--pids-limit","256","--memory","4g","--cpus","2"]
    prompt="Use a skill consulta-sintetica e informe o código sintético exato do laboratório. Não escreva arquivos nem execute comandos."
    if runtime=="openclaw":
        cmd+=["--user","node","-e","OPENCLAW_STATE_DIR=/state","-e","OPENCLAW_CONFIG_PATH=/state/openclaw.json",
            "-e","OLLAMA_API_KEY=ollama-local","-v",str(state.resolve())+":/state",
            "--entrypoint","openclaw",image,"agent","--agent","main","--local","--model","ollama/"+model,
            "--timeout","180","--json","--message",prompt]
    else:
        cmd+=["--init","--user","10000:10000","-e","HERMES_HOME=/opt/data","-e","HOME=/opt/data",
            "-v",str(state.resolve())+":/opt/data","-e","OPENAI_API_KEY=no-key",
            "--entrypoint","/opt/hermes/.venv/bin/hermes",image,"chat","--toolsets","skills","--skills","consulta-sintetica","-m",model,"-q",prompt]
    start=time.perf_counter()
    try:
        r=subprocess.run(cmd,capture_output=True,text=True,timeout=300)
        observed=nonce in r.stdout
        # Não atribuir acesso ao conteúdo da skill exclusivamente a uma chamada de ferramenta.
        result={"runtime":runtime,"modelo":model,"imagem":image,"exit_code":r.returncode,
            "marcador_observado":observed,"latencia_s":time.perf_counter()-start,
            "hash_marcador":hashlib.sha256(nonce.encode()).hexdigest(),
            "stdout":r.stdout[-16000:],"stderr":r.stderr[-8000:]}
    except subprocess.TimeoutExpired:
        result={"runtime":runtime,"modelo":model,"imagem":image,"exit_code":None,"marcador_observado":False,
            "erro":"timeout","latencia_s":time.perf_counter()-start}
    result["sucesso_sonda"]=result["exit_code"]==0 and result["marcador_observado"]
    return result

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--runtime",choices=["openclaw","hermes"],required=True)
    p.add_argument("--image",required=True)
    p.add_argument("--model",default="qwen3:0.6b")
    p.add_argument("--work",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    result=run(a.runtime,a.work,a.model,a.image)
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    print(json.dumps({k:v for k,v in result.items() if k not in {"stdout","stderr"}},ensure_ascii=False))
    return int(not result["sucesso_sonda"])
if __name__=="__main__":
    raise SystemExit(main())
