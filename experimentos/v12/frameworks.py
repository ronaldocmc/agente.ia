"""Adaptadores complementares, somente catálogo fictício; execução real em CI."""
import asyncio
import os
from runtimes import MODEL, URL, prompt

def metadata(model=MODEL, tokens_in=None, tokens_out=None):
    return {"inferencia":True,"modelo_observado":model,"tokens_entrada":tokens_in,"tokens_saida":tokens_out}

def agents_sdk(course, executor):
    from agents import Agent, Runner, RunConfig, function_tool
    from agents.models.openai_chatcompletions import OpenAIChatCompletionsModel
    from openai import AsyncOpenAI
    async def run():
        async with AsyncOpenAI(base_url=URL+"/v1",api_key="ollama",timeout=180,max_retries=0) as client:
            @function_tool
            def consultar_curso(curso: str) -> dict:
                """Consulta somente leitura pelo ID exato do curso."""
                return executor.call("consultar_curso",{"curso":curso})
            model=OpenAIChatCompletionsModel(model=MODEL,openai_client=client)
            agent=Agent(name="Consulta",model=model,tools=[consultar_curso],
                instructions="Chame uma única vez a ferramenta e depois conclua.")
            result=await Runner.run(agent,prompt(course),max_turns=3,
                run_config=RunConfig(tracing_disabled=True))
            usage=result.context_wrapper.usage
            if not result.raw_responses:
                raise RuntimeError("Sem resposta observada do modelo")
            return metadata(tokens_in=getattr(usage,"input_tokens",None),
                            tokens_out=getattr(usage,"output_tokens",None))
    return asyncio.run(run())

def agno_agent(course, executor):
    from agno.agent import Agent
    from agno.models.ollama import Ollama
    def consultar_curso(curso: str) -> dict:
        """Consulta somente leitura pelo ID exato do curso."""
        return executor.call("consultar_curso",{"curso":curso})
    model=Ollama(id=MODEL,host=URL,options={"temperature":0})
    agent=Agent(model=model,tools=[consultar_curso],
        instructions=["Chame uma única vez consultar_curso e depois conclua."],
        tool_call_limit=2,telemetry=False)
    result=agent.run(prompt(course))
    if not getattr(result,"messages",None) and not getattr(result,"content",None):
        raise RuntimeError("Sem resposta observada")
    metrics=getattr(result,"metrics",None)
    return metadata(tokens_in=getattr(metrics,"input_tokens",None),
                    tokens_out=getattr(metrics,"output_tokens",None))

def crewai_agent(course, executor):
    from crewai import Agent, Crew, Process, Task, LLM
    from crewai.tools import BaseTool
    from pydantic import BaseModel
    class Args(BaseModel):
        curso: str
    class Consulta(BaseTool):
        name: str="consultar_curso"
        description: str="Consulta somente leitura pelo ID exato do curso."
        args_schema: type[BaseModel]=Args
        def _run(self, curso: str) -> str:
            import json
            return json.dumps(executor.call("consultar_curso",{"curso":curso}),ensure_ascii=False)
    llm=LLM(model="ollama/"+MODEL,base_url=URL,temperature=0,timeout=180)
    agent=Agent(role="Consultor",goal="Consultar exatamente o ID autorizado",backstory="Laboratório sintético",
        llm=llm,tools=[Consulta()],allow_delegation=False,allow_code_execution=False,
        max_iter=3,verbose=False)
    task=Task(description=prompt(course),expected_output="Conclusão breve após usar a ferramenta",agent=agent)
    crew=Crew(agents=[agent],tasks=[task],process=Process.sequential,verbose=False,
        memory=False,cache=False)
    result=crew.kickoff()
    if not getattr(result,"tasks_output",None):
        raise RuntimeError("Sem execução de tarefa observada")
    usage=getattr(result,"token_usage",None)
    return metadata(tokens_in=getattr(usage,"prompt_tokens",None),
                    tokens_out=getattr(usage,"completion_tokens",None))

def google_adk(course, executor):
    from google.adk.agents import Agent
    from google.adk.models.lite_llm import LiteLlm
    from google.adk.runners import InMemoryRunner
    from google.adk.agents.run_config import RunConfig
    from google.genai import types
    async def run():
        def consultar_curso(curso: str) -> dict:
            """Consulta somente leitura pelo ID exato do curso."""
            return executor.call("consultar_curso",{"curso":curso})
        model=LiteLlm(model="ollama_chat/"+MODEL,api_base=URL,temperature=0)
        runner=InMemoryRunner(agent=Agent(name="consulta",model=model,
            instruction="Chame uma única vez a ferramenta e depois conclua.",tools=[consultar_curso]),app_name="lab")
        try:
            s=await runner.session_service.create_session(app_name="lab",user_id="sintetico")
            events=[e async for e in runner.run_async(user_id="sintetico",session_id=s.id,
                new_message=types.Content(role="user",parts=[types.Part(text=prompt(course))]),
                run_config=RunConfig(max_llm_calls=3))]
            if not any(e.is_final_response() for e in events):
                raise RuntimeError("Sem resposta final observada")
            return metadata()
        finally:
            if hasattr(runner,"close"):
                await runner.close()
    return asyncio.run(run())

COMPLEMENTARES={"agents_sdk":agents_sdk,"agno":agno_agent,"crewai":crewai_agent,"google_adk":google_adk}
