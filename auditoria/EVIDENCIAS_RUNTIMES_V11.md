# Evidências complementares — V1.1, PR #10

SHA homologado: 6745922e9cbaec68fa5ef1e275f5935ddc0af38f. Merge: 62762b370ecd96209785e2f9c291e8b2474884a5. Execução 30/11/2026 UTC.

| Tecnologia | Versão observada | Evidência | Limite |
|---|---|---|---|
| OpenAI Agents SDK | 0.26.0 | Runner, três cenários de consulta e retorno de ferramenta | ScriptedModel, sem inferência |
| Google ADK | 2.15.1 | Runner, sessões e três cenários de consulta | BaseLlm roteirizado, sem inferência |
| CrewAI | 1.15.45 | Crew sequencial, duas tarefas e contexto | LLM fixo, sem avaliar qualidade |
| n8n | 2.49.8 | Importação e execução CLI: ok, não encontrado, revisão, negado | Workflow determinístico, não integração n8n/Ollama |
| Ollama | 0.40.19 | Inferência e tool calling reais; 2 testes aprovados | Modelo pequeno, catálogo sintético; qualidade final não certificada |

[Logs dos cinco jobs](https://github.com/ronaldocmc/agente.ia/actions/runs/46339463336).
[Regressão](https://github.com/ronaldocmc/agente.ia/actions/runs/46339463246).
[Inventário](https://github.com/ronaldocmc/agente.ia/actions/runs/46339463243).

Ollama: qwen3:0.6b, ID observado 7df6b6e09427, 522 MB. Digest da imagem: sha256:7e8c7ba387b11b09dcce1eff1118b1ab433564ed263434a7730c209f2ee346f4.
n8n: digest sha256:9a83f64039070a846723cdf7d95b85db9ad1e6fadb38cad1ca12eceb04e04f33.
As versões e digests são registros, não lockfiles completos. Não houve uso de credenciais reais ou implantação institucional.

## Plataformas restantes
A homologação adicional separa instalação/CLI, baseline e execução supervisionada. Nenhum smoke test de versão comprova skills, agentes, integrações ou aprovação humana. Ver protocolo em laboratorios/tutoriais-tecnologia/PLATAFORMAS_V11.md.
