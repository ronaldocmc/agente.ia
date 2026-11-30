"""Runner real, modelo roteirizado; nenhuma chamada a provedor."""
import unittest
from agents import Agent, Runner, RunConfig, function_tool
from agents.testing import ScriptedModel, assistant_message, function_call
from core import consultar_curso

class TestAgents(unittest.IsolatedAsyncioTestCase):
    async def test_consulta(self):
        for curso, esperado in [("C001","ok"),("C999","nao_encontrado"),("","esclarecer")]:
            with self.subTest(curso=curso):
                observed=[]
                @function_tool
                def consultar(curso: str) -> dict:
                    """Consulta o catálogo sintético, somente leitura."""
                    r=consultar_curso(curso); observed.append(r); return r
                model=ScriptedModel([[function_call("consultar",{"curso":curso},call_id="c1")],[assistant_message("Consulta encerrada.")]])
                result=await Runner.run(Agent(name="Consulta",model=model,tools=[consultar]),"Consultar",max_turns=3,run_config=RunConfig(tracing_disabled=True))
                self.assertEqual(observed,[consultar_curso(curso)])
                self.assertEqual(observed[0]["status"],esperado)
                self.assertEqual(result.final_output,"Consulta encerrada.")
                self.assertTrue(any(i.get("type")=="function_call_output" for i in model.last_call.input))
                model.assert_complete()
if __name__=="__main__": unittest.main()
