"""Real-model synthetic end-to-end acceptance, no external accounts."""
import argparse
import json
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from voice_orchestrator import handle_voice
from core import connect, dispatch, decide
from voice import FasterWhisper, Piper, transcription_preview, validate_wav

def main():
    p=argparse.ArgumentParser()
    for name in ("stt","tts","out"):p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=False)
    stt,tts=FasterWhisper(a.stt),Piper(a.tts)
    request=tts.synthesize("Consultar minha agenda.")
    preview=transcription_preview(request,stt)
    with TemporaryDirectory() as temp:
        db,ledger=Path(temp)/"core.db",Path(temp)/"ledger.db"
        with closing(connect(db)) as c:
            proposal=dispatch(c,{"op":"propose","payload":{"kind":"task","title":"Tarefa sintética","due":None}})
            decide(c,proposal["id"],True)
        kw={"day":"2026-12-05"}
        refused=handle_voice(db,ledger,"voice-1",preview["transcript"],confirmed=False,**kw)
        assert not refused["executed"] and not ledger.exists()
        result=handle_voice(db,ledger,"voice-1",preview["transcript"],confirmed=True,**kw)
        assert result["executed"] and result["receipt"]["agent"]=="agenda"
        assert len(result["receipt"]["result"]["tasks"])==1
        replay=handle_voice(db,ledger,"voice-1",preview["transcript"],confirmed=True,**kw)
        assert replay["receipt"]["replayed"]
        response=tts.synthesize(result["speech"])
        assert validate_wav(response)>0
        (a.out/"request.wav").write_bytes(request)
        (a.out/"response.wav").write_bytes(response)
        evidence={"scope":"synthetic local worker, not live Paperclip/Hermes","preview":preview,"refused":refused,"result":result,"replayed":True,"gate":True}
        (a.out/"summary.json").write_text(json.dumps(evidence,ensure_ascii=False,indent=2),encoding="utf8")
        print(json.dumps(evidence,ensure_ascii=False))
if __name__=="__main__":main()
