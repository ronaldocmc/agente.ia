import unittest
from llm_trace_proxy import names,response_names
class TraceTests(unittest.TestCase):
    def test_names_only(self):
        self.assertEqual(names([{"function":{"name":"diva_local","parameters":{"secret":"not_logged"}}}]),["diva_local"])
        self.assertEqual(response_names({"message":{"tool_calls":[{"function":{"name":"diva_local","arguments":{"operation":"total"}}}]}}),["diva_local"])
        self.assertEqual(response_names({"choices":[{"delta":{"tool_calls":[{"function":{"name":"dispatch_action","arguments":"private"}}]}}]}),["dispatch_action"])
        self.assertEqual(response_names({"message":{"content":"fake tool call"}}),[])
