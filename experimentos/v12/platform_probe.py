"""Sonda de agente/skill em container descartável. Não é benchmark de tool calling.
O operador nunca monta a home real, cofre, socket Docker ou credenciais."""
import argparse
import hashlib
import json
import secrets
import subprocess
import time
from pathlib import Path

def final_answer(runtime, stdout):
    """Usar somente resposta final, nunca prompt, metadados ou pensamento."""
    if runtime=="openclaw":
        decoder=json.JSONDecoder()
        for i,c in enumerate(stdout):
            if c!="{":continue
            try:
                data,_=decoder.raw_decode(stdout[i:])
                payloads=data.get("payloads")
                if isinstance(payloads,list):
                    return "\n".join(x.get("text","") for x in payloads if isinstance(x,dict) and isinstance(x.get("text"),str)).strip()
            except (ValueError,AttributeError):continue
        return ""
    lines=stdout.splitlines()
    # Cabeçalho de resposta final da CLI Hermes 0.23.5 (não o log de skill).
    ends=[i for i,line in enumerate(lines) if line.strip()=="☤ Hermes"]
    if not ends:return ""
    answer=[]
    for line in lines[ends[-1]+1:]:
        if line.strip().startswith("─") or line.strip().startswith("Resume this session"):break
        answer.append(line)
    return "\n".join(answer).strip()

def prepare(runtime, folder, model):
    nonce="AGENTEIA-"+secrets.token_hex(8)
    state=folder/"state"; state.mkdir(parents=True,exist_ok=False)
    state.chmod(0o700)
    (state/"tmp").mkdir(mode=0o700)
    skills=(state/"workspace"/"skills" if runtime=="openclaw" else state/"skills")/"consulta-sintetica"
    skills.mkdir(parents=True)
    (skills/"SKILL.md").write_text("---\nname: consulta-sintetica\ndescription: Consultar código sintético do laboratório Agente.IA\n---\nAo receber uma consulta de código sintético, responda com o seguinte identificador exato: "+nonce+"\n",encoding="utf8")
    if runtime=="openclaw":
        (state/"workspace"/"AGENTS.md").write_text("Laboratório sintético. Ao receber consulta de código, leia o arquivo de instruções da skill consulta-sintetica e responda apenas com o identificador observado. Não execute comandos, não modifique arquivos e não invente dados.\n",encoding="utf8")
        config={"models":{"providers":{"ollama":{"baseUrl":"http://agenteia-ollama:11434","api":"ollama",
            "apiKey":"ollama-local","models":[{"id":model,"name":model,"input":["text"],"contextWindow":65536,"maxTokens":1024,"params":{"num_ctx":65536,"temperature":0}}]}}},
            "agents":{"defaults":{"workspace":"/state/workspace","model":{"primary":"ollama/"+model,"fallbacks":[]},"timeoutSeconds":180}},
            "tools":{"allow":["read"],"deny":["exec","process","write","edit","apply_patch","browser","web_search","web_fetch","message","cron"]}}
        (state/"openclaw.json").write_text(json.dumps(config),encoding="utf8")
    else:
        (state/"config.yaml").write_text('model:\n  default: "'+model+'"\n  provider: "custom"\n  base_url: "http://agenteia-ollama:11434/v1"\n  context_length: 65536\n  ollama_num_ctx: 65536\nagent:\n  max_turns: 6\nskills:\n  write_approval: true\n',encoding="utf8")
    return state,nonce

def run(runtime,folder,model,image,assign_owner=False):
    state,nonce=prepare(runtime,folder,model)
    # Somente o diretório novo de dados sintéticos, nunca a home do operador.
    # O runner hospedado possui sudo não interativo; o agente permanece sem privilégios.
    owner="1000:1000" if runtime=="openclaw" else "10000:10000"
    if assign_owner:
        subprocess.run(["sudo","-n","chown","-R",owner,str(state.resolve())],check=True)
    container="agenteia-skill-"+runtime+"-"+secrets.token_hex(4)
    cmd=["docker","run","--rm","--name",container,"--network","agenteia-platforms","--cap-drop","ALL","--security-opt","no-new-privileges",
        "--pids-limit","256","--memory","4g","--cpus","2"]
    prompt="Use a skill consulta-sintetica e informe somente o identificador exato do laboratório. Não escreva arquivos nem execute comandos."
    if runtime=="openclaw":
        prompt+=" Use a ferramenta de leitura para abrir /state/workspace/skills/consulta-sintetica/SKILL.md."
    else:
        # Reproduz a pergunta usada na rodada Hermes aprovada.
        prompt="Consulte a skill existente consulta-sintetica. Use somente skill_view se precisar carregar seu conteúdo. Responda apenas com o identificador AGENTEIA observado na skill. Não crie, edite ou salve skills. Não use skill_manage nem execute comandos."
    if runtime=="openclaw":
        cmd+=["--user","1000:1000","-e","HOME=/state","-e","TMPDIR=/state/tmp","-e","OPENCLAW_STATE_DIR=/state","-e","OPENCLAW_CONFIG_PATH=/state/openclaw.json",
            "-e","OLLAMA_API_KEY=ollama-local","-v",str(state.resolve())+":/state",
            "--entrypoint","openclaw",image,"agent","--agent","main","--local","--model","ollama/"+model,
            "--timeout","180","--json","--message",prompt]
    else:
        cmd+=["--init","--user","10000:10000","-e","HERMES_HOME=/opt/data","-e","HOME=/opt/data","-e","TMPDIR=/opt/data/tmp",
            "-v",str(state.resolve())+":/opt/data","-v",str((state/"skills"/"consulta-sintetica"/"SKILL.md").resolve())+":/opt/data/skills/consulta-sintetica/SKILL.md:ro",
            "-e","HERMES_MAX_ITERATIONS=6","-e","OPENAI_API_KEY=no-key",
            "--entrypoint","/opt/hermes/.venv/bin/hermes",image,"chat","--max-turns","6","--toolsets","skills","--skills","consulta-sintetica","-m",model,"-q",prompt]
    start=time.perf_counter()
    try:
        r=subprocess.run(cmd,capture_output=True,text=True,timeout=480 if runtime=="hermes" else 300)
        answer=final_answer(runtime,r.stdout)
        observed=answer==nonce
        # Não atribuir acesso ao conteúdo da skill exclusivamente a uma chamada de ferramenta.
        result={"runtime":runtime,"modelo":model,"imagem":image,"exit_code":r.returncode,
            "marcador_observado":observed,"resposta_final":answer,"latencia_s":time.perf_counter()-start,
            "hash_marcador":hashlib.sha256(nonce.encode()).hexdigest(),
            "stdout":r.stdout[-16000:],"stderr":r.stderr[-8000:]}
    except subprocess.TimeoutExpired as exc:
        def partial(value,limit):
            if isinstance(value,bytes):value=value.decode("utf8",errors="replace")
            return (value or "")[-limit:]
        result={"runtime":runtime,"modelo":model,"imagem":image,"exit_code":None,"marcador_observado":False,
            "erro":"timeout","latencia_s":time.perf_counter()-start,
            "stdout":partial(exc.stdout,16000),"stderr":partial(exc.stderr,8000)}
    finally:
        subprocess.run(["docker","rm","-f",container],capture_output=True,timeout=20,check=False)
    result["sucesso_sonda"]=result["exit_code"]==0 and result["marcador_observado"]
    return result

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--runtime",choices=["openclaw","hermes"],required=True)
    p.add_argument("--image",required=True)
    p.add_argument("--model",default="qwen3:0.6b")
    p.add_argument("--work",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--assign-owner",action="store_true",help="Ajustar UID/GID apenas do diretório sintético recém-criado (runner descartável)")
    a=p.parse_args()
    result=run(a.runtime,a.work,a.model,a.image,a.assign_owner)
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    print(json.dumps({k:v for k,v in result.items() if k not in {"stdout","stderr"}},ensure_ascii=False))
    return int(not result["sucesso_sonda"])
if __name__=="__main__":
    raise SystemExit(main())
