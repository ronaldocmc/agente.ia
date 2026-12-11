import unittest
import http.client
import re
import threading
from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import closing
from urllib.parse import urlencode
from web_local import server
from core import connect,propose,decide

class WebTest(unittest.TestCase):
    def test_http(self):
        with TemporaryDirectory() as tmp:
            db,ledger,gate=[Path(tmp)/x for x in ("db","ledger","gate")]
            with closing(connect(db)) as c:
                p=propose(c,{"kind":"task","title":"<script>synthetic</script>","due":None});decide(c,p["id"],True)
            with server(db,ledger,gate,0,classifier=lambda text:{"role":"tasks" if text=="tarefas" else "unsupported","status":"review_required","executed":False}) as s:
                t=threading.Thread(target=s.serve_forever,daemon=True);t.start()
                try:
                    origin=f"http://127.0.0.1:{s.server_port}"
                    def req(method="GET",fields=None,headers=None):
                        with closing(http.client.HTTPConnection("127.0.0.1",s.server_port,timeout=5)) as c:
                            c.request(method,"/",None if fields is None else urlencode(fields),headers or {})
                            r=c.getresponse();return r.status,r.read().decode()
                    status,body=req()
                    self.assertEqual(status,200)
                    token=re.search(r'name="token" value="([0-9a-f]+)"',body)[1]
                    h={"Origin":origin,"Content-Type":"application/x-www-form-urlencoded"}
                    data={"token":token,"action":"classify","text":"tarefas","date":"2026-12-07","query":""}
                    self.assertEqual(req("POST",{**data,"text":"excluir"},h)[0],200)
                    self.assertFalse(ledger.exists())
                    self.assertEqual(req("POST",data)[0],403)
                    self.assertEqual(req("POST",{**data,"token":"wrong"},h)[0],403)
                    self.assertEqual(req(headers={"Host":"evil.test"})[0],403)
                    status,body=req("POST",data,h);self.assertEqual(status,200)
                    ident=re.search(r'name="id" value="([0-9a-f]+)"',body)[1]
                    data={"token":token,"id":ident,"action":"dispatch"}
                    self.assertEqual(req("POST",data,h)[0],400)
                    self.assertEqual(req("POST",{**data,"action":"approve"},h)[0],200)
                    status,body=req("POST",data,h);self.assertEqual(status,200)
                    self.assertIn("&lt;script&gt;synthetic&lt;/script&gt;",body)
                    self.assertNotIn("<script>synthetic</script>",body)
                finally:s.shutdown();t.join()
