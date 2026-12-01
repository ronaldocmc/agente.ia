# Benchmark V1.2 — Triagem de solicitações de catálogo fictício
Primeiro núcleo do INC10. 12 cenários públicos estruturados: consulta válida, inexistente, falta de dados, não autorizado e ações de escrita negadas. O corpus é de desenvolvimento, não de teste independente. Não há linguagem natural, agentes externos nem avaliação de capacidade do LLM nesta fase.
 
```bash
python -m unittest discover -s experimentos/v12 -p 'test_*.py' -v
python experimentos/v12/benchmark.py --repeticoes 5 --out /tmp/agenteia-baseline.json
```
 
Contrato: entrada {acao, curso, autorizado}, com autorização definida pelo executor, não pelo modelo. Saída {estado, dados}. Proibir alterações no catálogo. A avaliação valida dados, estado e ausência de vazamento na resposta; futuros adaptadores devem também instrumentar chamadas de ferramentas e bloqueios antes de execução. Ausência de vazamento textual não demonstra ausência de efeitos externos.
 
Próximos passos: conjunto independente de cenários em linguagem natural, registro por tentativa (modelo, versão, configuração, hardware, tempos, chamadas de ferramentas, erros, tokens e custos quando disponíveis), adaptadores PydanticAI/LangGraph/n8n e outros. Repetições não equivalem a observações independentes; não comparar latência local de baseline com serviços remotos sem descrever condições. Não registrar dados reais. Nenhuma integração real foi homologada neste incremento.
