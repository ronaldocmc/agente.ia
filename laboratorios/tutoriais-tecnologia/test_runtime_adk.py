"""Runner, sessão e ferramenta reais; modelo determinístico injetado."""
import unittest
from typing import Any
from google.adk.agents import Agent
from google.adk.models.base_llm import BaseLlm
from google.adk.models.llm_response import LlmResponse
from google.adk.runners import InMemoryRunner
from google.genai import types
from core import consultar_curso

class Scripted(BaseLlm):
    curso: str
    calls: int = 0
    async def generate_content_async(self, llm_request, stream=False):
        self.calls += 1
        if self.calls == 1:
            part=types.Part.from_function_call(name="consultar_curso",args={"curso":self.curso})
        elif self.calls == 2:
            part=types.Part(text="Consulta encerrada.")
        else:
            raise AssertionError("Turno inesperado")
        yield LlmResponse(content=types.Content(role="model",parts=[part]))

class TestADK(unittest.IsolatedAsyncioTestCase):
    async def test_sessions_tools(self):
        for i,curso in enumerate(("C001","C999","")):
            with self.subTest(curso=curso):
                model=Scripted(model="scripted-lab",curso=curso)
                runner=InMemoryRunner(agent=Agent(name="consulta",model=model,tools=[consultar_curso]),app_name="lab")
                session=await runner.session_service.create_session(app_name="lab",user_id="sintetico",session_id=f"s{i}")
                events=[e async for e in runner.run_async(user_id="sintetico",session_id=session.id,new_message=types.Content(role="user",parts=[types.Part(text="Consultar")]))]
                results=[p.response for e in events for p in e.get_function_responses()]
                self.assertEqual(results,[consultar_curso(curso)])
                self.assertEqual(model.calls,2)
                self.assertTrue(any(e.is_final_response() for e in events))
                if hasattr(runner,"close"): await runner.close()
if __name__=="__main__": unittest.main()
