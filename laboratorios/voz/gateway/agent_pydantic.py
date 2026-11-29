"""Adaptador opcional PydanticAI com ferramenta de leitura fictícia."""
import os
from pydantic_ai import Agent
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openai import OpenAIProvider
from pydantic_ai.usage import UsageLimits
async def run_agent(text: str) -> str:
    base=os.getenv("OLLAMA_URL","http://127.0.0.1:11434").rstrip("/")
    model=os.environ["OLLAMA_MODEL"]
    agent=Agent(OpenAIChatModel(model,provider=OpenAIProvider(base_url=base+"/v1",api_key="ollama")),instructions="Assistente didático em português. A agenda é fictícia. Não alegue acesso a dados reais e não execute escrita.")
    @agent.tool_plain
    def consultar_agenda() -> str:
        """Retorna a agenda fictícia de demonstração, somente leitura."""
        return "Agenda fictícia: reunião às 9h e compromisso às 14h."
    result=await agent.run(text,usage_limits=UsageLimits(request_limit=4))
    return result.output
