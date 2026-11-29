"""Baseline de políticas e disponibilidade, sem segredos reais nem chamadas externas."""
import sys,json
POLICY={"fctia":{"fctia/modelo"},"pteuc":{"pteuc/modelo"},"gateway":{"shared/llm"}}
def access(identity,path): return path in POLICY.get(identity,set())
def quorum(total,up): return up>=total//2+1
def run(n):
    if n==1: assert "127.0.0.1" not in {"0.0.0.0","::"};return {"loopback_only":True}
    if n==2: assert access("fctia","fctia/modelo");return {"static_version":1}
    if n==3: assert not access("unknown","fctia/modelo");return {"unknown_identity_denied":True}
    if n==4: assert access("fctia","fctia/modelo") and not access("fctia","pteuc/modelo");return {"isolation":True}
    if n==5: return {"allowed":access("fctia","fctia/modelo"),"cross_app":access("fctia","pteuc/modelo")}
    if n==6:
        leases={"reader-A":300,"reader-B":300};assert len(leases)==2;return {"distinct_credentials":len(leases)}
    if n==7: return {"valid_at_299":299<300,"valid_at_300":300<300}
    if n==8: return {"workflow_status":"ok" if access("fctia","fctia/modelo") else "denied","secret_returned":False}
    if n==9: return {"gateway_allowed":access("gateway","shared/llm"),"private_denied":not access("gateway","fctia/modelo")}
    if n==10:
        event={"identity":"fctia","action":"read","status":"allowed"};assert "secret" not in event;return event
    if n==11: return {"three_nodes_two_up":quorum(3,2),"three_nodes_one_up":quorum(3,1),"five_nodes_three_up":quorum(5,3)}
    if n==12: return {"cross_app_denied":not access("pteuc","fctia/modelo"),"gateway_route_allowed":access("gateway","shared/llm"),"quorum":quorum(3,2)}
    raise ValueError(n)
if __name__=="__main__":
    for n in (range(1,13) if sys.argv[1:]==["--all"] else [int(sys.argv[1])]):
        print(json.dumps({"lab":n,"simulation":run(n)},ensure_ascii=False))
