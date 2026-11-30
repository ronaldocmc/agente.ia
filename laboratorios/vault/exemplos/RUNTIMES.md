# Homologação de runtimes e OpenBao

A execução usa GitHub Actions, sem chaves comerciais e sem dados reais. A matriz de testes cobre:

- PydanticAI: agente real com TestModel e verificação de ToolReturnPart; não comprova inferência de um LLM.
- LangGraph: grafo real com nó determinístico e estados; não comprova persistência distribuída ou inferência.
- Agno: execução real de FunctionCall; não comprova ciclo de decisão com modelo.
- OpenBao: contêiner descartável em modo dev, API real, AppRole, SecretID de uso único, política restrita, renovação, rotação sintética e revogação; não comprova TLS, recuperação ou produção.

A versão da imagem OpenBao foi escolhida a partir da documentação oficial: https://openbao.org/downloads/. O workflow registra pip freeze para reprodução; as dependências Python ainda não estão totalmente travadas. Consulte as execuções e logs antes de declarar aprovação. Nenhuma credencial institucional é necessária.

A execução do OpenBao real exige Docker em runner descartável. O modo dev não é seguro para produção. A porta é publicada apenas em loopback e o contêiner é removido ao fim do job.

## Evidências confirmadas
PydanticAI 2.77.0, LangGraph 1.2.24, Agno 3.2.1 e OpenBao 2.7.1 aprovados nos escopos acima, PR #3. [Relatório](../../../auditoria/EVIDENCIAS_RUNTIMES.md).

## Versão V1.0
A execução na main do commit 84ab7f2 foi confirmada: https://github.com/ronaldocmc/agente.ia/actions/runs/46332003611. Consulte a release e o commit correspondente para a execução final.
