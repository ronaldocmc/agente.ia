import unittest
import tempfile
from pathlib import Path
from openbot_probe import loopback,segment,turn,decode,run

class Fake:
    def __init__(self,pending=False):
        self.wait=pending;self.submissions=0
    def submit(self,agent,prompt,key):
        self.submissions+=1
        return {"messageId":"message-1","deliveries":[{"id":"delivery-1","recipientAgentId":agent}]}
    def delivery(self,agent,delivery):
        return {"id":delivery,"status":"running"} if self.wait else {"id":delivery,"status":"completed","turnId":"turn-1","answer":"resposta"}
    def pending(self,agent):
        return {"approvals":[{"requestId":"X"}],"prompts":[],"browserTakeovers":[]}
    def agents(self):
        return [{"id":"a","name":"AgenteIA-Triagem-Lab"},{"id":"b","name":"AgenteIA-Revisao-Lab"}]

class OpenBotContract(unittest.TestCase):
    def test_loopback(self):
        self.assertEqual(loopback("http://127.0.0.1:12345/"),"http://127.0.0.1:12345")
        for invalid in ("https://127.0.0.1:1","http://example.test:80","http://127.0.0.1:80@evil.test","http://127.0.0.1:80/a","http://127.0.0.1:80?x=y"):
            with self.assertRaises(ValueError):loopback(invalid)
        with self.assertRaises(ValueError):segment("../approvals")
    def test_completed(self):
        receipt=[];f=Fake()
        r=turn(f,"a","dados","key",10,receipt.append)
        self.assertEqual(r["turn_id"],"turn-1")
        self.assertEqual(receipt[0]["delivery_id"],"delivery-1")
        self.assertEqual(f.submissions,1)
    def test_pending_never_approve(self):
        f=Fake(True);r=turn(f,"a","dados","key",10,lambda x:None)
        self.assertEqual(r["status"],"supervisao_pendente")
        self.assertEqual(f.submissions,1)
    def test_decode(self):
        expected=[{"id":"A","curso_id":"C","status":"com_vagas","vagas":2}]
        self.assertEqual(decode('{"resultados":[{"id":"A","curso_id":"C","status":"com_vagas","vagas":2}],"aprovadas_automaticamente":0}',expected),expected)
        with self.assertRaises(ValueError):decode('{"resultados":[],"aprovadas_automaticamente":1}',expected)
    def test_only_lab_agents(self):
        with tempfile.TemporaryDirectory() as t:
            with self.assertRaises(ValueError):run(Fake(),"a","a",Path(t)/"out")
            with self.assertRaises(ValueError):run(Fake(),"a","real-agent",Path(t)/"out")
if __name__=="__main__":unittest.main()
