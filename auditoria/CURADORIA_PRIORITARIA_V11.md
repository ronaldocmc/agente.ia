# V1.1 — Revisão prioritária de evidências
Base examinada: 95c4f440269607513a597fc7df8ff2e63d1223a4. A revisão reconcilia registros internos, fichas e experimentos já registrados. Fontes oficiais existentes são referências para conferência futura; não foram revalidadas online neste incremento.

| Tecnologia | Evidência existente | Limite / próximo teste |
|---|---|---|
| n8n | Workflow e validação JS local | Importação e execução do workflow real |
| Ollama | Loop Python e respostas simuladas | Inferência e tool calling real |
| OpenAI Agents SDK | Tutorial e baseline | Runner com modelo controlado |
| Google ADK | Tutorial e baseline | Runner, sessão e ferramenta |
| LangGraph | 1.2.24, grafo determinístico real | Checkpoint e modelo |
| CrewAI | Tutorial e baseline | Crew e tarefas com runtime instalado |
| Hermes | Tutorial e práticas | Instalação e execução de skill |
| OpenClaw | Tutorial e práticas | Instalação e execução de skill |
| Grok Bot | Roteiro de conta e revisão | Recursos disponíveis e colaboração real |
| Agno | 3.2.1, FunctionCall sem LLM | Agent/Team e modelo |
| OpenBot | Baseline determinístico 4/4 | Runtime, licença e instalação |
| Paperclip | Tutorial e 12 práticas | Execução de organização e adaptador |
| PydanticAI | 2.77.0, TestModel | Modelo real e saída estruturada |
| OpenBao | 2.7.1, API real dev | TLS, backup, recuperação |
| MCP SDK | 1.30.0, stdio real 4/4 | HTTP protegido, operação institucional |

Evidências: [PR #2](EVIDENCIAS_2026-11-29.md), [PR #3](EVIDENCIAS_RUNTIMES.md), [PR #6](https://github.com/ronaldocmc/agente.ia/actions/runs/46336521742). FastMCP distribuído separadamente não é automaticamente certificado pelo teste do SDK MCP. As versões são as observadas, não necessariamente as mais recentes.

## Perfis ajustados
Agno e OpenBao: instalação em ambiente de teste comprovada, sem inferir segurança, custos ou modelos locais. OpenBot: perfil com referências e escopo explícito; requisitos ainda não confirmados. Campos desconhecidos permanecem desconhecidos. A redução de perfis totalmente vazios não significa certificação dos demais.

## Semântica
Ampliação dos contratos de domínio/alcance para predicados com papéis definidos. Uma relação tipada válida não comprova a verdade factual da afirmação. Os predicados ainda sem contrato são reportados separadamente.
