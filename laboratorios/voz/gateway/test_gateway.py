import os,unittest
os.environ["VOICE_MODE"]="demo"
os.environ["VOICE_TOKEN"]="test-only"
os.environ.pop("VOICE_TOKEN_FILE",None)
from fastapi.testclient import TestClient
from app import app
class GatewayTests(unittest.TestCase):
    def setUp(self):
        self.c=TestClient(app)
        self.headers={"Authorization":"Bearer test-only"}
    def test_health(self): self.assertEqual(self.c.get("/health").json()["mode"],"demo")
    def test_auth(self):
        self.assertEqual(self.c.post("/v1/agent",json={"text":"agenda"}).status_code,401)
        self.assertEqual(self.c.post("/v1/agent",json={"text":"agenda"},headers={"Authorization":"Bearer wrong"}).status_code,401)
    def test_agent(self):
        r=self.c.post("/v1/agent",json={"text":"agenda"},headers=self.headers)
        self.assertEqual(r.status_code,200)
        self.assertEqual(r.json()["provider"],"demo")
        self.assertIn("fictícia",r.json()["text"])
    def test_write(self):
        r=self.c.post("/v1/agent",json={"text":"cancelar reunião"},headers=self.headers)
        self.assertIn("não executada",r.json()["text"])
    def test_no_fake_stt(self):
        r=self.c.post("/v1/transcriptions",files={"file":("test.wav",b"test","audio/wav")},headers=self.headers)
        self.assertEqual(r.status_code,503)
    def test_no_fake_tts(self):
        self.assertEqual(self.c.post("/v1/speech",json={"text":"teste"},headers=self.headers).status_code,503)
    def test_bad_media(self):
        self.assertEqual(self.c.post("/v1/transcriptions",files={"file":("x.txt",b"x","text/plain")},headers=self.headers).status_code,415)
    def test_limits(self):
        self.assertEqual(self.c.post("/v1/agent",json={"text":"x"*8001},headers=self.headers).status_code,422)
    def test_cors(self):
        r=self.c.options("/v1/agent",headers={"Origin":"https://unknown.example","Access-Control-Request-Method":"POST"})
        self.assertEqual(r.status_code,400)
if __name__=="__main__": unittest.main()
