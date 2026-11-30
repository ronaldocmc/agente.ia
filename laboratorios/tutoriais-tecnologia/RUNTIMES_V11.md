# Homologação complementar V1.1

Usa o catálogo sintético e os exemplos existentes. Os jobs são independentes. Instalam versões disponíveis no momento da execução e registram as versões; ainda não constituem lockfile.

- OpenAI Agents SDK: Runner e pipeline de ferramenta reais com ScriptedModel (https://openai.github.io/openai-agents-python/testing/).
- Google ADK: InMemoryRunner, sessão e ferramenta reais com BaseLlm roteirizado (https://github.com/google/adk-python).
- CrewAI: Crew, tarefas e contexto reais com BaseLLM determinístico (https://github.com/crewAIInc/skills/tree/main/skills/test-crewai-project).
- n8n: importação e execução CLI de quatro variantes do workflow existente, comparando a saída do nó final com o baseline Python (https://docs.n8n.io/hosting/cli-commands/).
- Ollama: serviço local descartável, modelo qwen3:0.6b, inferência e tentativa de tool calling (https://docs.ollama.com/capabilities/tool-calling). A escolha de modelo pequeno limita a qualidade; falhas são registradas, não convertidas em aprovação.

Sem credenciais reais, dados institucionais, acesso ao servidor FCT ou provedores comerciais. SDKs com modelos roteirizados não validam inferência real. Os jobs não comprovam todos os recursos, segurança de produção ou eficácia educacional. OpenClaw, Hermes, OpenBot, Paperclip e Grok Bot exigem protocolos adicionais. A aprovação depende dos resultados efetivos do CI.

## Resultados observados
[Relatório da homologação PR #10](../../auditoria/EVIDENCIAS_RUNTIMES_V11.md). Cinco grupos aprovados nos escopos declarados. [Protocolo complementar](PLATAFORMAS_V11.md).
