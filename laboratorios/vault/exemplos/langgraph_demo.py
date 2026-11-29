from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from client import consultar_status

class State(TypedDict):
    status: str

def consultar(state: State) -> State:
    return consultar_status()

builder = StateGraph(State)
builder.add_node("consulta", consultar)
builder.add_edge(START, "consulta")
builder.add_edge("consulta", END)
graph = builder.compile()

if __name__ == "__main__":
    print(graph.invoke({"status": "PENDING"}))
