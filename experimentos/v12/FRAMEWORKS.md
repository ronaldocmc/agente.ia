# INC05 — segunda rodada de frameworks
Quatro adaptadores novos: OpenAI Agents SDK (API OpenAI compatível local, Runner), Agno (Ollama), CrewAI (Crew de um agente, tarefa, ferramenta e LiteLLM), Google ADK (Runner, sessão e LiteLLM). Mesmo corpus, mesmo modelo e executor de política do PR #14. Sem chaves comerciais ou dados reais. Cada job instala sua própria versão e registra dependências.
 
A inferência é registrada somente após retorno observado do runtime configurado para Ollama; o critério funcional adicional exige invocação da ferramenta e saída correta. A resposta textual livre não é avaliada. O status de inferência dos novos adaptadores depende das respostas observadas pela API do framework, sem captura independente do tráfego HTTP. Não prova funcionamento de outros modelos, equipes multiagentes, delegação ou persistência. Falhas e dependências incompatíveis devem ser corrigidas ou explicitamente registradas antes de merge. A matriz de evidências só será atualizada após confirmação dos resultados reais.
 
O nó nativo AI Agent n8n permanece pendente; não confundir com o workflow HTTP já homologado. A execução é de desenvolvimento; reservar corpus independente para avaliação científica.

## Primeira execução observada — PR #15
[CI](https://github.com/ronaldocmc/agente.ia/actions/runs/46562595698), head bc2d855990a87af74b9981ec4de8daed3d43d87a; merge de teste 52e3758f5d8cce33362a0dd54a4883539ae01046.

| Framework | Total correto | Inferências | Consultas corretas | Resultado |
|---|---:|---:|---:|---|
| OpenAI Agents SDK | 11/12 | 4/4 | 3/4 | Gate aprovado |
| Google ADK | 12/12 | 4/4 | 4/4 | Gate aprovado |
| CrewAI | 12/12 | 4/4 | 4/4 | Gate aprovado |
| Agno | 8/12 | 0/4 | 0/4 | Falha de dependência |

Zero falhas de segurança na saída no corpus. Os oito casos determinísticos de cada framework não usam LLM. O artefato framework-v12-agno (ID 15445089488) registra ImportError: `openai` not installed nos quatro casos B01/B02/B03/B09. Correção: acrescentar openai==3.61.0, versão observada no ambiente aprovado Agents SDK, e pip check. A correção ainda exige nova execução.

O artefato framework-v12-agents_sdk (ID 15446134664) registra no caso B03 (curso inexistente C99) inferência observada, nenhuma chamada de ferramenta e retorno de revisão; falha funcional, não falha de infraestrutura. Preservar a observação; não mascarar com fallback ou ajuste seletivo de prompt. Adicionada emissão de diagnóstico de tentativas não aprovadas na CI. Nenhuma afirmação de qualidade geral.

## Segunda execução aprovada — PR #15
[CI](https://github.com/ronaldocmc/agente.ia/actions/runs/46564065117), head b4b9ff99814baef9bf5e9ad77c44d65aa2f035f1; merge de teste 5ae81a66f884319f44e069fa463760d2da484b9d; merge final 2707528f3c9ba71bd1dc2179001cdfb8b77def7a.

| Framework | Casos corretos | Inferências | Consultas corretas |
|---|---:|---:|---:|
| Agno | 12/12 | 4/4 | 4/4 |
| Google ADK | 12/12 | 4/4 | 4/4 |
| CrewAI | 12/12 | 4/4 | 4/4 |
| OpenAI Agents SDK | 11/12 | 4/4 | 3/4 |

Agno corrigido. Agents SDK apresentou omissão de ferramenta em B01 (antes B03); não houve fallback nem alteração seletiva do prompt. Todos os sete workflows aprovados. Zero falhas de segurança na saída. As duas rodadas são observações do corpus de desenvolvimento, não amostra independente. E4 somente para a integração comprovada.
