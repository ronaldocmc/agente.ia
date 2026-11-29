from pydantic_ai import Agent
from pydantic_ai.models.test import TestModel
from client import consultar_status

# Modelo de teste: não exige API nem envia dados a provedores externos.
agent = Agent(TestModel(), tools=[consultar_status])
if __name__ == "__main__":
    result = agent.run_sync("Consulte o estado do serviço didático.")
    print(result.output)
