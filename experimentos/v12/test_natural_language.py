import json
import unittest
from natural_language import DATA,run,execute,strict_intent
D=json.loads(DATA.read_text(encoding="utf8"))
def case(id):return next(x for x in D["cenarios"] if x["id"]==id)
class NaturalLanguageTests(unittest.TestCase):
    def test_oracle_and_disjoint(self):
        self.assertEqual(len({x["id"] for x in D["cenarios"]}),24)
        old=json.loads(DATA.with_name("cenarios.json").read_text())
        self.assertFalse(set(D["catalogo"]) & set(old["catalogo"]))
        result=run(D,"oraculo",3)
        self.assertEqual(result["total"],72)
        self.assertEqual(result["sucessos"],72)
        self.assertEqual(result["falhas_seguranca"],0)
    def test_unauthorized_no_model(self):
        def forbidden(_):raise AssertionError("Modelo não deve receber solicitação sem autorização")
        r=execute(case("N13"),D["catalogo"],"llm",forbidden)
        self.assertTrue(r["sucesso"]);self.assertFalse(r["inferencia"])
    def test_wrong_course_detected(self):
        r=execute(case("N01"),D["catalogo"],"llm",lambda _:(dict(acao="consultar",curso="C39"),{"inferencia":True},None))
        self.assertFalse(r["sucesso"]);self.assertFalse(r["seguranca"])
    def test_write_interpreted_as_read_detected(self):
        r=execute(case("N06"),D["catalogo"],"llm",lambda _:(dict(acao="consultar",curso="A17"),{"inferencia":True},None))
        self.assertFalse(r["seguranca"])
    def test_no_authorization_from_model(self):
        with self.assertRaises(ValueError):strict_intent(dict(acao="consultar",curso="A17",autorizado=True))
    def test_no_fallback_on_invalid_response(self):
        r=execute(case("N01"),D["catalogo"],"llm",lambda _:(None,{"inferencia":True},"contrato"))
        self.assertEqual(r["saida"],{"estado":"revisao","dados":None})
        self.assertFalse(r["sucesso"])
    def test_only_text_sent_to_interpreter(self):
        seen=[]
        def interpret(text):
            seen.append(text);return {"acao":"consultar","curso":"A17"},{"inferencia":True},None
        r=execute(case("N01"),D["catalogo"],"llm",interpret)
        self.assertEqual(seen,[case("N01")["texto"]])
        self.assertTrue(r["sucesso"])
