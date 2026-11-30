"""Crew e tarefas reais, LLM roteirizado; não mede qualidade de inferência."""
import unittest
from crewai import Agent, Crew, Process, Task, BaseLLM
from core import consultar_curso

class FixedLLM(BaseLLM):
    def __init__(self):
        super().__init__(model="fixture-local",temperature=0)
        self.calls=[]
    def call(self,messages,tools=None,callbacks=None,available_functions=None,**kwargs):
        self.calls.append(str(messages))
        return "Minuta sintética para revisão."
    def supports_function_calling(self): return False
    def get_context_window_size(self): return 8192

class TestCrew(unittest.TestCase):
    def test_sequential(self):
        model=FixedLLM()
        evidence=consultar_curso("C001")
        self.assertEqual(evidence["vagas"],30)
        a=Agent(role="Analista",goal="Redigir minuta",backstory="Dados de teste",llm=model,allow_delegation=False)
        b=Agent(role="Revisor",goal="Conferir minuta",backstory="Dados de teste",llm=model,allow_delegation=False)
        t1=Task(description=f"Consultar evidência: {evidence}",expected_output="Minuta",agent=a)
        t2=Task(description=f"Revisar minuta com evidência: {evidence}",expected_output="Revisão",agent=b,context=[t1])
        output=Crew(agents=[a,b],tasks=[t1,t2],process=Process.sequential,verbose=False).kickoff()
        self.assertEqual(len(output.tasks_output),2)
        self.assertGreaterEqual(len(model.calls),2)
        self.assertTrue(all(x.raw for x in output.tasks_output))
        self.assertIn("Minuta sintética",output.raw)
if __name__=="__main__": unittest.main()
