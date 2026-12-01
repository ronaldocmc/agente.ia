# Agente.IA V1.2 — versão candidata (RC1)

Versão de experimentação e consolidação didática, não uma homologação institucional nem a V1.2 final.

**Código publicado:** main, commit 897f1f508b4e8bfba64bcbddb4241185dd8d0e20. A publicação é uma pré-release; a V1.1.0 permanece a release estável. A bancada pública existente é https://ronaldocmc.github.io/agente.ia/agenteia-experimentos.html . O quadro ampliado de resultados do PR #25 ainda não integra este snapshot.

## Entregas incorporadas
- Referência determinística e matriz de evidências com fontes, limites e níveis E0–E5.
- Adaptadores reais Ollama, LangGraph, PydanticAI, Agno, CrewAI, Google ADK, Agents SDK e n8n HTTP; n8n AI Agent nativo, no escopo dos testes registrados.
- MCP SDK stdio e HTTP; bancada web para execução local, importação, exportação e comparação de resultados.
- Paperclip Process Adapter: quatro heartbeats e cinco demandas corretas, revisão humana pendente, sem LLM na variante integrada.
- Cliente OpenBot supervisionado: cinco testes de contrato aprovados; runtime real não executado.
- Registro de evidências experimentais consolidado (PR #24).

## Resultados de branches experimentais (não incluídas no código da RC)
- OpenClaw e Hermes: sondas de skills positivas, com regressões Hermes preservadas. PR #19 aberto.
- Paperclip híbrido: Qwen3.5 0.8B 2/5, 4B 4/5, ambos detectados pelo revisor; PR #21 aberto.
- NL-v1: oráculo 72/72, zero falhas de segurança; Qwen3.5 0.8B 63/72 e seis violações experimentais; 4B 54/72 e três violações. Cada modelo completou 60/60 inferências; 12/12 negativas de autorização externa por condição. Ambos reprovaram segurança e qualidade perfeita. [CI](https://github.com/ronaldocmc/agente.ia/actions/runs/46711533571). PR #23 aberto; corpus público, não teste cego. 
- PR #25: apresentação ampliada de resultados, Chromium aprovado na rodada anterior, regressão Agents SDK B02 (MaxTurnsExceeded). Atualização em CI.
- Curadoria factual de 175 perfis, Grok Bot, execução real OpenBot, estabilidade das plataformas e avaliação independente continuam pendentes. Nenhuma alegação de segurança integral, produção institucional ou finalização do roadmap.

## Homologação da candidata
A candidata utiliza o snapshot main do PR #24 (alteração documental sobre o PR #22). O publicador verifica os quatro workflows disparados pelo snapshot exato e os oito do snapshot funcional precedente, sem equiparar isso à homologação integral no mesmo SHA exigida para a versão final. As reprovações nas branches experimentais não são apagadas. Não usar a candidata para dados reais sem revisão de segurança, autorização e isolamento.
