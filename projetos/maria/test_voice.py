import io
import wave
import unittest
from voice import validate_wav,transcription_preview,MAX_BYTES
def wav(seconds=1):
    b=io.BytesIO()
    with wave.open(b,"wb") as w:
        w.setnchannels(1);w.setsampwidth(2);w.setframerate(16000)
        w.writeframes(b"\x00\x00"*16000*seconds)
    return b.getvalue()
class Stub:
    def __init__(self,text):self.text=text
    def transcribe(self,data):return self.text
class VoiceTest(unittest.TestCase):
    def test_pcm(self):self.assertEqual(validate_wav(wav()),1)
    def test_review(self):
        r=transcription_preview(wav(),Stub("  Registre uma tarefa  "))
        self.assertEqual(r["transcript"],"Registre uma tarefa")
        self.assertEqual(r["status"],"review_required")
        self.assertFalse(r["executed"])
    def test_bad_audio(self):
        for b in (b"bad",b"x"*(MAX_BYTES+1),wav()[:-2],wav(121)):
            with self.subTest(length=len(b)),self.assertRaises(ValueError):validate_wav(b)
    def test_empty_transcript(self):
        with self.assertRaises(ValueError):transcription_preview(wav(),Stub(" "))
if __name__=="__main__":unittest.main()
