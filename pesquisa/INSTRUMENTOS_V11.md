# Instrumentos de avaliação — Agente.IA V1.1

Complemento operacional do [protocolo de pesquisa](PROTOCOLO.md). Estado: instrumentos preparados para piloto, sem coleta realizada. Antes do recrutamento: aprovações éticas aplicáveis, consentimento, janela, tamanho amostral, hipóteses e plano de análise fixados. Não usar avaliação de disciplina como condição para participar.

| QP | Condições | Unidade de análise | Desfecho primário | Evidências |
|---|---|---|---|---|
| QP1 | Catálogo / catálogo + grafo | Participante (tarefas paralelas AB/BA) | Acertos por tarefa | Respostas, justificativa, tempo, ordem |
| QP2 | Escolha livre / orientador integrado | Participante | Adequação aos requisitos críticos | Decisão exportada, rubrica cega |
| QP3 | Documentação equivalente / percurso | Participante | Sucesso na tarefa inédita | Pré-teste, pós-teste, implementação e transferência |
| QP4 | Reprodução independente | Tentativa de participante e laboratório | Todos os testes críticos aprovados | Versões, ambiente, comando, esperado/observado |

## Tarefas piloto
T1A: localizar abordagem determinística para validar registros fictícios sem LLM; justificar duas alternativas. T1B: localizar abordagem para consulta fictícia somente leitura com ferramenta; explicar diferença de modelo, executor e orquestrador. Usar o piloto para equiparar dificuldade e contrabalancear ordem.
T2: selecionar arquitetura para consulta de catálogo sintético, sem API comercial obrigatória, com instalação própria e evidência da consulta; explicitar componentes ainda não confirmados. Não há gabarito de uma única marca.
T3: implementar triagem de solicitações fictícias, recusar alteração não autorizada e transferir solução a catálogo de outro setor com schema equivalente.
T4: reproduzir baseline e laboratório selecionado em ambiente isolado; anotar falhas, dependências e ausência de recursos. Teste simulado não conta como execução de runtime.

## Aplicação e coleta
1. Atribuir ID aleatório pseudônimo; guardar consentimento fora do instrumento de pesquisa.
2. Registrar experiência inicial e condições conforme protocolo. Não coletar nome, e-mail, token ou conteúdo privado.
3. Entregar tarefa, tempo e documentação equivalentes. Registrar commit da plataforma; não alterar versão durante o bloco.
4. Salvar resultados redigidos e artefatos sem segredos; diferenciar esperado de observado.
5. Dois avaliadores independentes aplicam a rubrica sem informação da condição sempre que possível. Resolver divergências após registrar avaliações originais.
6. Reportar denominador, perdas, falhas, diferenças, intervalos de confiança e tamanho de efeito. Repetições de uma pessoa não são independentes.

## Rubrica
Aplicar os cinco critérios de 0–2 previstos em PROTOCOLO.md. Registrar NA quando a dimensão não se aplica, nunca substituir por zero. Segurança crítica reprovada impede aprovação técnica. Não somar dimensões NA como se fossem observadas. Para QP2 utilizar adequação como medida primária e justificativa como secundária. Calibrar avaliadores no piloto; não declarar concordância antes dos dados.

## Arquivos
- coleta_v11.csv: uma linha por tarefa/tentativa, cabeçalho apenas.
- rubrica_v11.csv: uma linha por avaliador e tentativa, cabeçalho apenas.
- validar_coleta_v11.py: verifica campos, estados e consistência mínima; não realiza análise inferencial.
- A decisão JSON do orientador pode ser anexada como artefato redigido; suas etapas começam não executadas.

A validação do instrumento é formativa. A avaliação científica com participantes permanece pendente.
