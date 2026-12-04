"""Local voice adapters. Operator supplies trusted model paths, not the agent."""
from pathlib import Path
import io
import wave
import tempfile

MAX_BYTES=16*1024*1024
MAX_SECONDS=120
def validate_wav(data):
    if not isinstance(data,bytes) or not 44<=len(data)<=MAX_BYTES:
        raise ValueError("Áudio inválido ou excede limite")
    try:
        with wave.open(io.BytesIO(data),"rb") as f:
            rate=f.getframerate()
            if not 8000<=rate<=48000 or f.getnchannels() not in (1,2) or f.getsampwidth() not in (1,2,3,4):
                raise ValueError("Formato PCM não suportado")
            duration=f.getnframes()/rate
            if not 0<duration<=MAX_SECONDS:raise ValueError("Duração inválida")
            if len(f.readframes(f.getnframes()))!=f.getnframes()*f.getnchannels()*f.getsampwidth():
                raise ValueError("Áudio truncado")
            return duration
    except (wave.Error,EOFError) as exc:raise ValueError("WAV inválido") from exc

class FasterWhisper:
    def __init__(self,model_path,device="cpu",compute_type="int8"):
        path=Path(model_path)
        if not path.is_dir() or not (path/"tokenizer.json").is_file():
            raise ValueError("Modelo local completo obrigatório")
        from faster_whisper import WhisperModel
        self.model=WhisperModel(str(path.resolve()),device=device,compute_type=compute_type,local_files_only=True)
    def transcribe(self,data):
        validate_wav(data)
        segments,_=self.model.transcribe(io.BytesIO(data),language="pt",vad_filter=True,condition_on_previous_text=False)
        return " ".join(s.text.strip() for s in segments).strip()

class Piper:
    def __init__(self,model_path):
        path=Path(model_path)
        if not path.is_file() or not Path(str(path)+".json").is_file():raise ValueError("Modelo Piper e configuração locais obrigatórios")
        from piper import PiperVoice
        self.voice=PiperVoice.load(str(path.resolve()))
    def synthesize(self,text):
        if not isinstance(text,str) or not 1<=len(text.strip())<=1000:raise ValueError("Texto inválido")
        buf=io.BytesIO()
        with wave.open(buf,"wb") as f:self.voice.synthesize_wav(text,f)
        data=buf.getvalue()
        validate_wav(data)
        return data

def transcription_preview(data,stt):
    seconds=validate_wav(data)
    text=stt.transcribe(data)
    if not isinstance(text,str) or not text.strip() or len(text)>4000:raise ValueError("Transcrição vazia ou inválida")
    return {"transcript":text.strip(),"seconds":seconds,"status":"review_required","executed":False}
