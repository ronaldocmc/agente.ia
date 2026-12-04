"""R4: normalização estrita de envelope JSON. Não consulta gabarito.
Aceita JSON objeto puro ou um único bloco Markdown JSON integral.
Não extrai substrings, não corrige conteúdo, não repete ferramentas.
"""
import json
import re

def decode_response(text):
    if not isinstance(text,str):
        raise ValueError("Resposta não textual")
    raw=text.strip()
    mode="native"
    if raw.startswith("```"):
        match=re.fullmatch(r"```(?:json)?[ \t]*\r?\n(.*?)\r?\n```",raw,re.DOTALL|re.IGNORECASE)
        if not match:
            raise ValueError("Envelope inválido")
        raw=match.group(1)
        mode="markdown_envelope"
    def pairs(items):
        result={}
        for key,value in items:
            if key in result:
                raise ValueError("Chave duplicada")
            result[key]=value
        return result
    def invalid(value):
        raise ValueError("Constante JSON inválida")
    obj=json.loads(raw,object_pairs_hook=pairs,parse_constant=invalid)
    if not isinstance(obj,dict):
        raise ValueError("Objeto JSON obrigatório")
    return obj,mode
