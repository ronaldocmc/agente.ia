import argparse
from agno.agent import Agent
from client import consultar_status

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", help="ID de um modelo Ollama local instalado")
    args = parser.parse_args()
    if not args.model:
        # Testa a função que será registrada como ferramenta, sem inferência.
        print(consultar_status())
    else:
        from agno.models.ollama import Ollama
        agent = Agent(model=Ollama(id=args.model), tools=[consultar_status])
        agent.print_response("Use consultar_status e informe o estado do serviço.")
