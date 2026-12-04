import unittest
from structured_response import decode_response
class StructuredResponseTest(unittest.TestCase):
    def test_native(self):
        self.assertEqual(decode_response('{"value":1}'),({"value":1},"native"))
    def test_envelope(self):
        self.assertEqual(decode_response('```json\n{"value":1}\n```'),({"value":1},"markdown_envelope"))
    def test_reject(self):
        for raw in ['texto {"value":1}', '{"a":1,"a":2}', '{"a":NaN}', '[]', '```json\n{"a":1}\n``` extra', '{"a":1} {"b":2}']:
            with self.subTest(raw=raw),self.assertRaises(ValueError):
                decode_response(raw)
if __name__=="__main__": unittest.main()
