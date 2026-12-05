"""Local voice orchestration contract, not a live Paperclip or Hermes process."""
import re
from worker import execute

def handle_voice(db, ledger, task_id, transcript, *, confirmed, day):
    if confirmed is not True:
        return {"executed":False,"status":"not_confirmed"}
    if not isinstance(transcript,str) or len(transcript)>4000:
        return {"executed":False,"status":"unsupported"}
    command=re.sub(r"[.!?]+$","",transcript.strip()).casefold()
    if command not in {"consultar minha agenda","consultar agenda","qual é minha agenda"}:
        return {"executed":False,"status":"unsupported"}
    receipt=execute(db,ledger,{"task_id":task_id,"agent":"agenda","request":{"op":"day","date":day}})
    result=receipt["result"]
    speech=f"Você tem {len(result['appointments'])} compromissos, {len(result['tasks'])} tarefas e {len(result['reminders'])} lembretes no painel local."
    return {"executed":True,"status":"completed","receipt":receipt,"speech":speech}
