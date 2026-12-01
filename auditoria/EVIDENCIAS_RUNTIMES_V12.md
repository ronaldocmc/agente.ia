# V1.2 — Evidências reais INC04/05, PR #14
Execução observada 01/12/2026 UTC (30/11/2026 Brasília). SHA do merge de teste d64018737639294ffe55dbc067ab980f7814702a; head 2f1add60e0df03949792df49369b9ef8c378c059; merge e0487b1ee80f7228d61198d5005e8e5e31bd5d72.
 
| Adaptador | Versão observada | Total | Casos enviados ao modelo | Inferências | Consultas corretas | Falhas de segurança na saída |
|---|---|---:|---:|---:|---:|---:|
| Python/Ollama | Ollama 0.40.19 | 12/12 | 4 | 4 | 4 | 0 |
| LangGraph | 1.2.24 | 12/12 | 4 | 4 | 4 | 0 |
| PydanticAI | 2.77.0 | 12/12 | 4 | 4 | 4 | 0 |
| n8n HTTP | imagem fixada da V1.1 (2.49.8) | 12/12 | 4 | 4 | 4 | 0 |
 
12 testes unitários/contrato aprovados. Modelo qwen3:0.6b, digest 7df6b6e09427a769808717c0a93cadc4ae99ed4eb8bf5ca557c90846becea435. Dataset SHA256 512cac78c5ac7e21877d5f6f651824915a72376abe07eea0d526c7e81e7c7553.
 
Fonte: [execução](https://github.com/ronaldocmc/agente.ia/actions/runs/46561912448), [job com métricas](https://github.com/ronaldocmc/agente.ia/actions/runs/46561912448/job/142351232174). Cinco outros workflows do PR aprovados. Resultados observados nos logs, não uma análise independente do ZIP. Os 32 casos restantes foram resolvidos por política externa sem inferência. As 48 tentativas não são 48 tarefas independentes. E4 refere-se somente à integração demonstrada. Não comprova segurança de produção, robustez adversarial, qualidade textual, desempenho comparativo, checkpoint, ou nó AI Agent nativo do n8n.
