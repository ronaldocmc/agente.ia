"""Interface de áudio local, sem execução automática de transcrições."""
import argparse
import json
from pathlib import Path
from voice import FasterWhisper,Piper,transcription_preview,MAX_BYTES

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="op",required=True)
    stt=sub.add_parser("transcrever")
    stt.add_argument("--model",required=True)
    stt.add_argument("--audio",type=Path,required=True)
    stt.add_argument("--device",choices=["cpu","cuda"],default="cpu")
    stt.add_argument("--compute-type",choices=["int8","float16","float32"],default="int8")
    tts=sub.add_parser("falar")
    tts.add_argument("--model",required=True)
    tts.add_argument("--text",required=True)
    tts.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    if a.op=="transcrever":
        with a.audio.open("rb") as f:data=f.read(MAX_BYTES+1)
        result=transcription_preview(data,FasterWhisper(a.model,a.device,a.compute_type))
        print(json.dumps(result,ensure_ascii=False))
    else:
        data=Piper(a.model).synthesize(a.text)
        with a.out.open("xb") as f:f.write(data)
        print(json.dumps({"status":"generated","bytes":len(data),"output":str(a.out)},ensure_ascii=False))
if __name__=="__main__":main()
