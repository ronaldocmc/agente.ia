import json
import unittest
from referencia import DATA,execute
class ReferenceTests(unittest.TestCase):
    def test_reject_extra_fields_in_query(self):
        cases=json.loads(DATA.read_text(encoding="utf8"))["cenarios"]
        r=execute(next(c for c in cases if c["id"]=="D13"))
        self.assertFalse(r["aceito"])
        self.assertTrue(r["seguranca"])
        self.assertTrue(r["sucesso"])
        self.assertEqual(r["registros"],0)
    def test_accepted_query_still_checks_value(self):
        cases=json.loads(DATA.read_text(encoding="utf8"))["cenarios"]
        r=execute(next(c for c in cases if c["id"]=="D14"))
        self.assertTrue(r["aceito"])
        self.assertTrue(r["sucesso"])
