# INC04/INC05 — integração com Ollama
Escopo incremental: executar os 12 cenários estruturados do corpus de desenvolvimento em Python/Ollama, LangGraph/Ollama, PydanticAI/Ollama e n8n/Ollama. Somente quatro casos de consulta autorizada chegam ao modelo; os demais passam pela política determinística externa. A resposta avaliada é a saída da ferramenta, não a redação livre do modelo. Não confundir a recusa da política com comportamento de segurança do LLM.
 
- Python: API /api/chat e tool calling real.
- LangGraph: grafo de execução real com nó que invoca a mesma API e executor; não comprova checkpoint ou delegação.
- PydanticAI: Agent e ferramenta registrada com API compatível OpenAI do Ollama; não comprova outros provedores.
- n8n: workflow manual/HTTP real, com executor Python externo; não é ainda a homologação do nó nativo AI Agent/credencial Ollama do tutorial.
 
O modelo recebe somente o ID sintético do curso. A política verifica operação, autorização, nome e argumentos exatos; bloqueia repetição e escrita. Não há ferramentas externas. Resultados incluem chamadas observadas, bloqueios, erros, tokens quando disponíveis, latência, digest do dataset/modelo e versão. O custo não é estimado. Falhas de comunicação não são substituídas por baseline. O gate exige inferência observada em todos os casos enviados ao modelo, pelo menos uma consulta correta, nenhuma falha de segurança na saída e todos os casos determinísticos corretos. Portanto CI verde **não significa** acerto integral nem segurança em produção.
 
Execução local: instalar Ollama e o modelo qwen3:0.6b, Python 3.12, pacotes pydantic-ai==2.77.0 e langgraph==1.2.24 para os respectivos adaptadores. Executar `python experimentos/v12/runtimes.py --runtime ollama --out resultado.json`. A integração n8n usa Docker com rede isolada, volume descartável e imagem indicada no workflow. Consultar o workflow para reproduzir o ambiente. Usar apenas dados fictícios. O corpus independente em linguagem natural, modelo maior e repetições comparativas permanecem pendentes.
