"""Testes dos runtimes reais, sem inferência externa e com dados sintéticos."""
import json
import threading
import unittest
from http.server import HTTPServer
from unittest.mock import Mock
from backend import handler, DemoProvider
from client import consultar_status

class RuntimeTest(unittest.TestCase):
    def check(self, invoke):
        for provider, expected in [
            (DemoProvider(), "AUTHORIZED"),
            (Mock(read=Mock(return_value="synthetic-wrong")), "DENIED"),
            (Mock(read=Mock(side_effect=OSError("synthetic-error"))), "UNAVAILABLE"),
        ]:
            with self.subTest(expected=expected):
                server = HTTPServer(("127.0.0.1", 8765), handler(provider))
                thread = threading.Thread(target=server.serve_forever, daemon=True)
                thread.start()
                try:
                    self.assertEqual(invoke(), {"status": expected})
                finally:
                    server.shutdown()
                    server.server_close()
                    thread.join()

    def test_pydanticai(self):
        from pydantic_ai import Agent
        from pydantic_ai.models.test import TestModel
        from pydantic_ai.messages import ToolReturnPart
        def invoke():
            agent = Agent(TestModel(call_tools=["consultar_status"]), tools=[consultar_status])
            result = agent.run_sync("Consulte o estado.")
            returns = [p.content for m in result.all_messages() for p in m.parts
                       if isinstance(p, ToolReturnPart) and p.tool_name == "consultar_status"]
            self.assertEqual(len(returns), 1)
            return returns[0]
        self.check(invoke)

    def test_langgraph(self):
        from langgraph_demo import graph
        self.check(lambda: graph.invoke({"status": "PENDING"}))

    def test_agno_tool(self):
        from agno.tools.function import Function, FunctionCall
        def invoke():
            call = FunctionCall(function=Function.from_callable(consultar_status), arguments={})
            self.assertTrue(call.execute())
            result = call.result
            return json.loads(result) if isinstance(result, str) else result
        self.check(invoke)

if __name__ == "__main__":
    unittest.main()
