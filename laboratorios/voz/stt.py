"""Transcrição local de arquivo autorizado; depende de faster-whisper e modelo."""
import argparse
from pathlib import Path
from faster_whisper import WhisperModel
p=argparse.ArgumentParser()
p.add_argument("audio",type=Path)
p.add_argument("--model",default="small")
a=p.parse_args()
if not a.audio.is_file() or a.audio.stat().st_size>50*1024*1024: raise SystemExit("Arquivo ausente ou maior que 50 MB")
model=WhisperModel(a.model,device="cpu",compute_type="int8")
segments,_=model.transcribe(str(a.audio),language="pt")
print(" ".join(s.text.strip() for s in segments))
