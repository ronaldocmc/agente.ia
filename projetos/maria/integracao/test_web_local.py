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
                    for kind in ("task","appointment","reminder","memory"):
                        payload={"token":token,"action":"record_propose","kind":kind,"title":"novo "+kind,"due":"2026-12-15T14:00:00-03:00" if kind in ("appointment","reminder") else ""}
                        status,body=req("POST",payload,h);self.assertEqual(status,200)
                        rid=re.search(r'name="record_id" value="([0-9a-f]+)"',body)[1]
                        with closing(connect(db)) as core:
                            self.assertIsNone(core.execute("SELECT id FROM items WHERE id=?",(rid,)).fetchone())
                        decision={"token":token,"record_id":rid,"action":"record_reject" if kind=="memory" else "record_approve"}
                        self.assertEqual(req("POST",decision,h)[0],200)
                        self.assertEqual(req("POST",decision,h)[0],200)
                        with closing(connect(db)) as core:
                            count=core.execute("SELECT count(*) FROM items WHERE id=?",(rid,)).fetchone()[0]
                            self.assertEqual(count,0 if kind=="memory" else 1)
                    self.assertEqual(req("POST",{"token":token,"action":"record_propose","kind":"appointment","title":"sem fuso","due":"2026-12-15T14:00:00"},h)[0],400)
                    payload={"token":token,"action":"finance_prepare","kind":"expense","cents":"3200","category":"transporte","description":"teste financeiro","day":"2026-12-11"}
                    status,body=req("POST",payload,h);self.assertEqual(status,200)
                    fid=re.search(r'name="finance_id" value="([0-9a-f]+)"',body)[1]
                    report={"token":token,"action":"finance_report","start":"2026-12-01","end":"2026-12-31","category":""}
                    self.assertIn("&quot;expense_cents&quot;: 0",req("POST",report,h)[1])
                    self.assertEqual(req("POST",{"token":token,"action":"finance_approve","finance_id":fid},h)[0],200)
                    self.assertIn("&quot;expense_cents&quot;: 3200",req("POST",report,h)[1])
                    self.assertEqual(req("POST",{**payload,"cents":"3.2"},h)[0],400)
                finally:s.shutdown();t.join()
