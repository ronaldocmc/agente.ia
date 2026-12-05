"""Local voice-to-core bridge; explicit operator confirmation, read-only scope."""
import argparse
from contextlib import closing
from datetime import datetime, timezone
import json
from pathlib import Path
import re
from core import connect, dispatch
from voice import FasterWhisper, Piper, transcription_preview, MAX_BYTES

def route_reviewed(c, transcript, *, confirmed, day):
    if confirmed is not True:
        return {"status":"not_confirmed","executed":False}
    command=re.sub(r"[.!?]+$", "", transcript.strip()).casefold()
    if command not in {"consultar minha agenda","consultar agenda","qual é minha agenda"}:
        return {"status":"unsupported","executed":False}
    result=dispatch(c,{"op":"day","date":day})
    speech=f"Você tem {len(result['appointments'])} compromissos, {len(result['tasks'])} tarefas e {len(result['reminders'])} lembretes no painel local."
    return {"status":"completed","executed":True,"result":result,"speech":speech}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("db","audio","stt","tts","out"):
        p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--day",default=datetime.now(timezone.utc).date().isoformat())
    a=p.parse_args()
    with a.audio.open("rb") as f: data=f.read(MAX_BYTES+1)
    preview=transcription_preview(data,FasterWhisper(a.stt))
    print(json.dumps(preview,ensure_ascii=False))
    if input("Confirme a transcrição digitando confirmar: ").strip()!="confirmar":
        return
    with closing(connect(a.db)) as c:
        result=route_reviewed(c,preview["transcript"],confirmed=True,day=a.day)
    print(json.dumps(result,ensure_ascii=False))
    if result["executed"]:
        audio=Piper(a.tts).synthesize(result["speech"])
        with a.out.open("xb") as f: f.write(audio)

if __name__=="__main__": main()
