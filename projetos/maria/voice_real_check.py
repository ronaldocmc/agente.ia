"""Real-model smoke test with synthetic spoken Portuguese.
No user audio. Measures round-trip lexical fidelity, not independent STT quality.
"""
import argparse
import hashlib
import json
import re
import time
import unicodedata
from pathlib import Path
from voice import FasterWhisper,Piper,validate_wav,transcription_preview
PHRASES=("Bom dia, Maria.","Consultar minha agenda.","Tenho uma reunião amanhã.")
def words(s):
    s=unicodedata.normalize("NFKD",s.casefold())
    return re.findall(r"[a-z0-9]+","".join(c for c in s if not unicodedata.combining(c)))
def distance(a,b):
    row=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        nxt=[i]
        for j,y in enumerate(b,1):
            nxt.append(min(row[j]+1,nxt[-1]+1,row[j-1]+(x!=y)))
        row=nxt
    return row[-1]
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--stt",required=True)
    p.add_argument("--tts",required=True)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=False)
    stt=FasterWhisper(a.stt)
    tts=Piper(a.tts)
    rows=[]
    for i,text in enumerate(PHRASES):
        t=time.perf_counter()
        audio=tts.synthesize(text)
        synth=time.perf_counter()-t
        t=time.perf_counter()
        preview=transcription_preview(audio,stt)
        infer=time.perf_counter()-t
        ref,hyp=words(text),words(preview["transcript"])
        rows.append({"reference":text,**preview,"wer":distance(ref,hyp)/len(ref),"edits":distance(ref,hyp),"reference_words":len(ref),"tts_seconds":synth,"stt_seconds":infer,"sha256":hashlib.sha256(audio).hexdigest()})
        (a.out/f"synthetic-{i}.wav").write_bytes(audio)
    wer=sum(r["edits"] for r in rows)/sum(r["reference_words"] for r in rows)
    gate=wer<=0.35 and all(not r["executed"] and r["status"]=="review_required" for r in rows)
    summary={"scope":"synthetic Portuguese TTS-STT round trip","wer_normalized":wer,"gate":gate,"rows":rows}
    (a.out/"summary.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf8")
    print(json.dumps(summary,ensure_ascii=False))
    return 0 if gate else 1
if __name__=="__main__":raise SystemExit(main())
