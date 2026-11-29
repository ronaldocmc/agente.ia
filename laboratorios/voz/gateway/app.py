"""Gateway de voz didático. Não expor diretamente à internet."""
import asyncio, hmac, os, subprocess, tempfile, time
from pathlib import Path
from functools import lru_cache
from urllib.parse import urlsplit
import httpx
from fastapi import FastAPI, File, Form, UploadFile, Header, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel, Field

MODE=os.getenv("VOICE_MODE","demo")
AGENT_PROVIDER=os.getenv("VOICE_AGENT_PROVIDER","ollama")
if AGENT_PROVIDER not in {"ollama","pydanticai"}: raise RuntimeError("VOICE_AGENT_PROVIDER inválido")
TOKEN=os.getenv("VOICE_TOKEN","")
TOKEN_FILE=os.getenv("VOICE_TOKEN_FILE","")
if TOKEN_FILE:
    TOKEN=Path(TOKEN_FILE).read_text().strip()
if MODE not in {"demo","real"}: raise RuntimeError("VOICE_MODE inválido")
if MODE=="real" and not TOKEN: raise RuntimeError("Configure autenticação para modo real")
ORIGINS=[s.strip() for s in os.getenv("VOICE_ORIGINS","http://localhost:8000,http://127.0.0.1:8000").split(",") if s.strip()]
if "*" in ORIGINS: raise RuntimeError("Configure origens explícitas")
MAX_AUDIO=20*1024*1024
LOCK=asyncio.Semaphore(1)
app=FastAPI(title="Agente.IA — Voice Gateway experimental",version="0.1.0")
app.add_middleware(CORSMiddleware,allow_origins=ORIGINS,allow_methods=["GET","POST"],allow_headers=["Content-Type","Authorization"],allow_credentials=False)
def authorize(authorization: str|None=Header(default=None)):
    if TOKEN and not hmac.compare_digest(authorization or "", "Bearer "+TOKEN):
        raise HTTPException(401,"Não autorizado")
class Text(BaseModel):
    text:str=Field(min_length=1,max_length=8000)
@app.get("/health")
def health():
    return {"status":"ok","mode":MODE,"inference_verified":False}
@lru_cache(maxsize=1)
def whisper():
    from faster_whisper import WhisperModel
    return WhisperModel(os.getenv("WHISPER_MODEL","small"),device=os.getenv("WHISPER_DEVICE","cpu"),compute_type=os.getenv("WHISPER_COMPUTE","int8"))
def stt(path,language):
    segments,_=whisper().transcribe(str(path),language=language,vad_filter=True)
    return " ".join(s.text.strip() for s in segments)
@app.post("/v1/transcriptions",dependencies=[Depends(authorize)])
async def transcribe(file:UploadFile=File(...),language:str=Form("pt")):
    if language not in {"pt","en","es"}: raise HTTPException(422,"Idioma não suportado nesta bancada")
    if not (file.content_type or "").startswith("audio/"): raise HTTPException(415,"Tipo de mídia inválido")
    data=await file.read(MAX_AUDIO+1)
    await file.close()
    if not data or len(data)>MAX_AUDIO: raise HTTPException(413,"Áudio vazio ou acima do limite")
    if MODE=="demo": raise HTTPException(503,"STT real não configurado; demo não inventa transcrição")
    start=time.monotonic()
    try:
        async with LOCK:
            with tempfile.TemporaryDirectory() as tmp:
                path=Path(tmp)/"audio"
                path.write_bytes(data)
                # Limitar duração decodificada antes da inferência.
                import av
                with av.open(str(path)) as media:
                    if media.duration is None or media.duration>120*av.time_base:
                        raise HTTPException(422,"Duração desconhecida ou superior a 120 segundos")
                text=await asyncio.to_thread(stt,path,language)
    except HTTPException: raise
    except Exception: raise HTTPException(422,"Não foi possível processar o áudio") from None
    return {"text":text,"provider":"faster-whisper","elapsed_ms":round((time.monotonic()-start)*1000)}
def demo(text):
    t=text.lower()
    if any(x in t for x in ("alterar","cancelar","marcar","agendar","excluir")): return "Operação de escrita não executada."
    if any(x in t for x in ("agenda","reuni","compromisso","amanh")): return "Agenda fictícia: reunião às 9h e compromisso às 14h."
    return "Agente didático sem LLM. Consulte a agenda fictícia."
async def ollama(text):
    base=os.getenv("OLLAMA_URL","http://127.0.0.1:11434").rstrip("/")
    u=urlsplit(base)
    if u.scheme not in {"http","https"} or not u.hostname or u.username or u.password or u.query or u.fragment:
        raise RuntimeError("OLLAMA_URL inválida")
    model=os.getenv("OLLAMA_MODEL","")
    if not model: raise RuntimeError("Configure OLLAMA_MODEL")
    async with httpx.AsyncClient(timeout=60,follow_redirects=False,trust_env=False) as client:
        r=await client.post(base+"/api/chat",json={"model":model,"stream":False,"messages":[{"role":"system","content":"Assistente de laboratório. Não afirme ter acesso a agendas reais, não execute ações externas."},{"role":"user","content":text}]})
        r.raise_for_status()
        return r.json()["message"]["content"]
@app.post("/v1/agent",dependencies=[Depends(authorize)])
async def agent(body:Text):
    start=time.monotonic()
    try:
        if MODE=="demo": result=demo(body.text)
        else:
            async with LOCK:
                if AGENT_PROVIDER=="pydanticai":
                    from agent_pydantic import run_agent
                    result=await asyncio.wait_for(run_agent(body.text),timeout=60)
                else: result=await ollama(body.text)
        return {"text":result[:8000],"provider":"demo" if MODE=="demo" else AGENT_PROVIDER,"elapsed_ms":round((time.monotonic()-start)*1000)}
    except Exception: raise HTTPException(503,"Agente indisponível") from None
def synthesize(text):
    model=os.getenv("PIPER_MODEL","")
    if not model or not Path(model).is_file(): raise RuntimeError("Configure PIPER_MODEL")
    with tempfile.TemporaryDirectory() as tmp:
        dest=Path(tmp)/"speech.wav"
        subprocess.run([os.getenv("PIPER_BIN","piper"),"--model",model,"--output_file",str(dest)],input=text.encode(),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=60,check=True)
        return dest.read_bytes()
@app.post("/v1/speech",dependencies=[Depends(authorize)])
async def speech(body:Text):
    if MODE=="demo": raise HTTPException(503,"TTS real não configurado; use a síntese do navegador")
    try:
        async with LOCK: data=await asyncio.to_thread(synthesize,body.text)
    except Exception: raise HTTPException(503,"Síntese indisponível") from None
    return Response(data,media_type="audio/wav",headers={"Cache-Control":"no-store"})
