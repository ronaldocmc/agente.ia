"""Experimentos determinísticos de conceitos, não serviços de voz reais."""
import json,sys,math
def wer(ref,hyp):
    a,b=ref.lower().split(),hyp.lower().split()
    if not a: raise ValueError("referência vazia")
    row=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        nxt=[i]
        for j,y in enumerate(b,1): nxt.append(min(row[j]+1,nxt[-1]+1,row[j-1]+(x!=y)))
        row=nxt
    return row[-1]/len(a)
def rms(samples):
    return math.sqrt(sum(x*x for x in samples)/len(samples)) if samples else 0
def tool(intent,confirmed=False):
    if intent=="consultar_agenda": return {"status":"ok","result":"Reunião fictícia às 10h"}
    if intent=="alterar_agenda": return {"status":"confirmed" if confirmed else "confirmation_required"}
    return {"status":"denied"}
def run(n):
    if n==1: return {"capture_limit_s":30,"storage":"memory","upload":False}
    if n==2: return {"wer":wer("reunião amanhã cedo","reunião amanhã tarde")}
    if n==3: return {"text":"Olá, teste de voz.","synthetic":True}
    if n==4: return {"stt_ms":350,"agent_ms":800,"tts_ms":250,"network_ms":150,"total_ms":1550}
    if n==5: return {"read":tool("consultar_agenda"),"write":tool("alterar_agenda")}
    if n==6: return {"unique_events":list(dict.fromkeys(["A","A","B"])),"sent":False}
    if n==7: return {"silence":rms([0]*160)>100,"signal":rms([500,-500]*80)>100}
    if n==8: return {"frames":[1,2,3],"ordered":True,"network_used":False}
    if n==9: return {"playing_before":True,"playing_after":False,"external_action_reversed":False}
    if n==10: return {"sequential_ms":1550,"illustrative_overlap_ms":950}
    if n==11: return {"modular_ms":1550,"native_example_ms":900,"measured":False}
    if n==12: return {"query":tool("consultar_agenda"),"unknown":tool("executar_codigo"),"write":tool("alterar_agenda"),"confirmed":tool("alterar_agenda",True)}
    raise ValueError(n)
if __name__=="__main__":
    for n in (range(1,13) if sys.argv[1:]==["--all"] else [int(sys.argv[1])]):
        print(json.dumps({"lab":n,"simulation":run(n)},ensure_ascii=False))
