import unittest
from simular import run,access,quorum
class TestOpenBaoBaseline(unittest.TestCase):
    def test_expected(self):
        expected=[
            {"loopback_only":True},{"static_version":1},{"unknown_identity_denied":True},
            {"isolation":True},{"allowed":True,"cross_app":False},{"distinct_credentials":2},
            {"valid_at_299":True,"valid_at_300":False},
            {"workflow_status":"ok","secret_returned":False},
            {"gateway_allowed":True,"private_denied":True},
            {"identity":"fctia","action":"read","status":"allowed"},
            {"three_nodes_two_up":True,"three_nodes_one_up":False,"five_nodes_three_up":True},
            {"cross_app_denied":True,"gateway_route_allowed":True,"quorum":True}]
        for n,value in enumerate(expected,1):
            with self.subTest(lab=n): self.assertEqual(run(n),value)
    def test_isolation(self):
        for identity,path in [("unknown","fctia/modelo"),("pteuc","fctia/modelo"),("gateway","pteuc/modelo"),("fctia","shared/llm"),("fctia","fctia/other")]:
            with self.subTest(identity=identity,path=path): self.assertFalse(access(identity,path))
    def test_quorum(self):
        for n in (3,5):
            for up in range(n+1):
                self.assertEqual(quorum(n,up),up>=n//2+1)
    def test_invalid_lab(self):
        with self.assertRaises(ValueError): run(13)
if __name__=="__main__": unittest.main()
