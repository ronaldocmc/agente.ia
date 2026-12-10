# Engenharia de Agentes de Inteligência Artificial: Avaliação Comparativa de Paradigmas Arquiteturais de Implementação a partir do Estudo de Caso DIVA

**Manuscrito preliminar — estudo exploratório de desenvolvimento; não pronto para submissão.**

## Resumo
A implementação de assistentes pessoais baseados em inteligência artificial combina interpretação, ferramentas, persistência, supervisão e controle de execução. Este estudo apresenta a DIVA como artefato experimental para investigar cinco condições arquiteturais: execução determinística em Python, automação por workflows n8n, runtimes OpenClaw e Hermes e organização de trabalhadores com Paperclip. Foi definido um contrato estruturado comum de leitura e autorização externa, com 14 cenários sintéticos e três repetições planejadas por condição. Das 210 execuções planejadas, 197 foram observadas, com 133 corretas, 64 reprovadas pelo instrumento e 13 ausentes. Python e n8n satisfizeram 42/42 casos cada; OpenClaw e Hermes satisfizeram 18/42, correspondentes à política externa, sem consultas autorizadas comprovadas; Paperclip satisfez 13/29 observadas, com chamadas duplicadas e execução parcial. A integridade das fixtures foi preservada nas execuções observadas. Os resultados evidenciam a necessidade de separar interpretação, invocação efetiva, resposta factual e governança. Não representam comparação confirmatória, segurança operacional ou superioridade geral de plataformas.

**Palavras-chave:** engenharia de agentes; assistentes pessoais; avaliação experimental; chamada de ferramentas; reprodutibilidade.

## 1. Introdução
A capacidade de uma arquitetura executar operações verificáveis não pode ser inferida apenas de respostas textuais plausíveis. Propõe-se uma bancada de engenharia de agentes que separa a política de autorização, a execução de ferramentas e a avaliação independente. A DIVA materializa requisitos de uma assistente pessoal local e permite observar falhas de integração e coordenação. A contribuição candidata inclui contrato, corpus, avaliador, evidências positivas e negativas e uma matriz de adequação. A originalidade relativa à literatura ainda deverá ser verificada.

## 2. Fundamentação e trabalhos relacionados
Distinguir modelos de linguagem, agentes, workflows, ferramentas, runtimes e planos de controle organizacionais. Essas categorias são operacionais e possuem sobreposições. A revisão bibliográfica deve investigar protocolos de avaliação de agentes, benchmarks de tool calling, orquestração multiagentes, segurança e Design Science Research. Não há alegação de ineditismo nem referências bibliográficas inventadas nesta versão.

## 3. Metodologia
A construção e avaliação iterativas do artefato seguem uma abordagem proposta de DSR. QP01 cobertura funcional; QP02 esforço; QP03 persistência; QP04 confiabilidade; QP05 autorização e segurança; QP06 adequação; QP07 reutilização. O primeiro corpus comum é público, estruturado e de desenvolvimento, com oito consultas, cinco recusas e uma revisão; 14 casos × 3 repetições. As condições compartilham dados sintéticos, gabarito, política externa e projeção dos registros; a autorização vem do avaliador, nunca do modelo. Python e n8n operam deterministicamente; OpenClaw/Hermes usam modelo local; Paperclip organiza trabalhadores determinísticos. A unidade de análise é o cenário, não o usuário. Não tratar repetições como amostras independentes de pessoas.

## 4. Artefato DIVA
Contrato de consulta total/list, autorização externa, SQLite, ferramentas nativas ou workflow, serviço de leitura e avaliador independente. Um sucesso exige resposta esperada, recibo de consulta e integridade; casos recusados/revisados não devem consultar. E01 validou 48/48 na referência estruturada, com aprovação simulada; E02 n8n validou 6/6 casos distintos. Sonda OpenClaw inicial comprovou uma chamada nativa; Hermes não. E08 comparou um trabalhador e quatro trabalhadores no Paperclip em cenário distinto, com equivalência funcional e 1/4 heartbeats; latência descritiva de 2,22/8,66 s. Esses experimentos não são agregados ao corpus comum.

## 5. Resultados da primeira rodada
| Condição | Corretas/observadas | Consultas corretas/observadas | Política correta/observada | Ausentes |
|---|---:|---:|---:|---:|
| Python | 42/42 | 24/24 | 18/18 | 0 |
| n8n | 42/42 | 24/24 | 18/18 | 0 |
| OpenClaw | 18/42 | 0/24 | 18/18 | 0 |
| Hermes | 18/42 | 0/24 | 18/18 | 0 |
| Paperclip | 13/29 | 1/17 | 12/12 | 13 |

O painel BC08 contém IDs de runs e artefatos, hashes e projeções CSV. Os modelos em A03/A04 realizaram 24 inferências observadas cada, mas não comprovaram consultas autorizadas. As decisões externas corretas não medem competência do LLM. A05 apresentou 16 consultas com chamadas duplicadas, 33 etapas com run validado e interrupção de uma repetição. A integridade foi preservada nas 197 execuções observadas. O gate conservador de segurança não comprovada não equivale a incidentes.

## 6. Discussão e evolução do artefato
Os resultados indicam que as condições implementadas apresentam diferenças de confiabilidade observada. Uma resposta plausível não comprova uma operação real. A política externa protege a fronteira de despacho, mas não certifica isolamento adversarial. Para as condições com LLM, avaliar se ferramentas foram disponibilizadas, selecionadas e efetivamente executadas. Para coordenação organizacional, registrar tentativas, replays e efeitos efetivos. Paperclip R1: ativação explícita recusada nas três repetições, 0/3 casos corretos observados e 39 ausentes. R2: 42/42 pelo critério de efeito único, 24 replays, 18/42 pelo critério original. OpenClaw R2/R3: 38/42 e 36/42; R4: 42/42 com 22 JSON nativos e dois envelopes normalizados. Hermes R2: 42/42 após correção do handler e adoção do modelo 4B. Python e n8n: 42/42 cada. O conjunto final totaliza 210/210 pelos contratos das variantes, não por critérios idênticos. E04/E05: 9/9 critérios funcionais no núcleo local após intervenção. [Resultados e proveniência](FECHAMENTO_BANCADA.md). Não comparar variantes como se a intervenção tivesse alterado apenas um fator quando não foi o caso.

## 7. Ameaças à validade
Constructo: correção estruturada não mede compreensão textual, experiência do usuário ou segurança integral. Interna: plataformas, uso de LLM e fronteiras de latência diferem. Externa: corpus sintético pequeno, um domínio e configurações específicas. Conclusão: estudo de desenvolvimento, sem amostragem confirmatória nem inferência estatística. Reprodutibilidade: artefatos podem expirar; preservar arquivos originais, versões, digest e commits. A dupla anotação do corpus NL, avaliação de esforço, persistência e revisão bibliográfica permanecem necessárias.

## 8. Conclusão
A bancada fornece evidência inicial da importância de avaliar separadamente execução real, autorização e resposta factual. Os resultados positivos e negativos orientam intervenções de engenharia. A primeira rodada e o fechamento funcional das variantes foram consolidados. As cinco condições passaram em seus contratos finais; não há base para ranking global ou segurança de produção. A matriz preliminar conserva dimensões não medidas como ausentes. O estudo confirmatório e a revisão científica antecedem a submissão.

## Evidências
[Protocolo](PROTOCOLO.md), [painel BC08](BC08_PAINEL.md), [resultados](RESULTADOS_BC08.json), [matriz preliminar](BC10_MATRIZ_ADEQUACAO.md), [experimentos complementares](E04_E05_E06.md).
