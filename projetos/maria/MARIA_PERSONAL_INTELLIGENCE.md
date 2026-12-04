# Mar.IA — Personal Intelligence System
Projeto integrador independente da DIVA no ecossistema unesp.IA. A DIVA permanece estudo de caso, laboratório e artefato científico; reutilização exige avaliação, não compartilhamento implícito de dados, credenciais ou estado.

## 1. Visão
Inspirada na experiência ficcional de uma assistente que acompanha o usuário, Mar.IA é uma arquitetura evolutiva de inteligência pessoal: compreende solicitações, recupera contexto autorizado, planeja, coordena ferramentas e agentes, registra evidências e acompanha eventos. Não se propõe consciência, autonomia irrestrita, monitoramento invasivo ou reprodução das capacidades de um personagem. Personal Intelligence System descreve a visão arquitetural, não uma capacidade integral já implementada.

**Mais que uma assistente, uma inteligência que acompanha você.**
Conhece. Compreende. Organiza. Executa. Aprende. Antecipa.

## 2. Arquitetura de referência
```mermaid
flowchart TD
 U[Usuário: texto, voz, interfaces] --> I[Identidade e contexto de sessão]
 I --> O[Orquestrador Mar.IA]
 O --> C[Memória e recuperação contextual]
 O --> P[Planejamento e validação semântica]
 P --> G[Política de autorização independente do LLM]
 G -->|Consulta permitida| E[Executor de skills e agentes]
 G -->|Ação sensível| H[Revisão humana]
 H -->|Autorização vinculada à proposta| E
 E --> S[Conectores autorizados: MCP e APIs]
 S --> V[Validação, proveniência e registro]
 V --> O
 T[Eventos e rotinas autorizadas] --> O
 O --> R[Resposta e acompanhamento]
```
A autorização precede qualquer acesso a dados ou execução. Recuperação contextual também passa por política independente, antes de consultar a memória. O diagrama é lógico, não especificação de infraestrutura implantada.

| Camada | Responsabilidade | Alternativas candidatas |
|---|---|---|
| Interação | Texto, áudio, imagem, confirmação | Web, STT/TTS, canais autorizados |
| Inteligência | Interpretação, planejamento, decomposição | Ollama, PydanticAI, LangGraph, outros modelos |
| Contexto | Histórico selecionado, preferências, referências | SQLite no laboratório; PostgreSQL/pgvector, Obsidian, GraphRAG como evolução |
| Execução | Skills tipadas, agentes especializados | OpenClaw, Hermes, PydanticAI, Paperclip para organização |
| Integração | Acesso restrito a serviços | MCP, n8n, APIs autorizadas |
| Confiança | Política, credenciais, supervisão e auditoria | unesp.IA Vault, RBAC, isolamento, confirmação humana |
| Operação | Eventos, filas, agendamento, rastreabilidade | Agendador, n8n, workers persistentes |

Não instalar todas as alternativas simultaneamente. Comparar arquiteturas com o mesmo contrato e corpus. A seleção tecnológica depende da evidência, dos requisitos e do ambiente.

## 3. Mapa funcional e estado inicial

| Capacidade | Objetivo | Evidência/limite inicial |
|---|---|---|
| Mar.IA Dia | Consolidar compromissos, tarefas e lembretes | Referência DIVA; implementação Mar.IA planejada |
| Mar.IA Agenda | Planejar, registrar, consultar | Referência DIVA; implementação Mar.IA planejada |
| Mar.IA Memória | Recuperar conhecimento com fontes e controle do usuário | Implementação própria planejada |
| Mar.IA Voz | Interação falada | Laboratórios de voz do Agente.IA; integração pessoal ponta a ponta pendente |
| Mar.IA Conecta | Conectores com menor privilégio | Contratos e laboratórios MCP/n8n; contas pessoais reais não configuradas |
| Mar.IA Agentes | Delegação e revisão de tarefas | Kits comparativos; orquestração pessoal autônoma não comprovada |
| Mar.IA Proativa | Rotinas e acompanhamento por eventos | Referência DIVA; execução contínua Mar.IA planejada |

## 4. Jornada integrada de referência
- Manhã: solicitar resumo diário com compromissos, tarefas e fontes; indicar dados indisponíveis, sem inventar.
- Durante o dia: consultar informação autorizada, propor tarefa ou lembrete, solicitar confirmação antes de efetivar ação sensível.
- Após confirmação: executar somente a proposta exata, registrar origem, resultado e identificador, impedir duplicidade.
- Noite: consolidar alterações confirmadas e propor planejamento seguinte. Não transformar inferências em fatos nem enviar mensagens sem autorização.
- Eventos: somente rotinas explicitamente habilitadas pelo usuário, com pausa, cancelamento e limites. Sem vigilância indiscriminada.

## 5. Roadmap próprio
| ID | Entrega | Critério verificável | Estado |
|---|---|---|---|
| MA01 | Identidade e especificação | Página, navegação, compatibilidade e arquitetura documentadas | identidade e visão em revisão |
| MA02 | Jornada diária local | Cenário sintético completo, relatório com fontes e estados | planejado |
| MA03 | Orquestrador e validação de intenção | Contratos tipados, autorização externa, falha fechada, testes adversariais | planejado |
| MA04 | Memória pessoal | CRUD autorizado, proveniência, exportação, correção e exclusão | planejado |
| MA05 | Skills e agentes | Delegação rastreada, revisão e testes de equivalência entre runtimes | planejado |
| MA06 | Voz integrada | STT/TTS de laboratório, confirmação de ação e tratamento de erros | planejado |
| MA07 | Rotinas proativas | Agendamento autorizado, deduplicação, pausa, expiração, auditoria | planejado |
| MA08 | Conectores reais | Sandbox, consentimento revogável, escopos mínimos, testes negativos | bloqueado até segurança |
| MA09 | Segurança operacional | Isolamento por usuário, Vault, RBAC, backups e restauração testada | planejado |
| MA10 | Avaliação e piloto | Protocolo prospectivo, revisão humana, resultados negativos preservados | planejado |

MA02–07 usam dados sintéticos até homologar isolamento, autorização e operação. MA08 depende de MA09 e autorização expressa do operador. Relacionamento com INC13–20 (V1.3): validação, GraphRAG, memória, skills, voz, proatividade e observabilidade. INC21–24 (V1.4) são pré-requisitos para dados e contas reais. Não substituir o roadmap geral nem antecipar a V1.2 final.

## 6. Critérios de confiança
A LLM nunca concede permissão a si mesma, não recebe segredos de aprovação e não executa comandos arbitrários. Ações externas exigem política independente; confirmação é vinculada a parâmetros, identidade, prazo e idempotência. Sem autorização ou diante de ambiguidade, negar ou encaminhar para revisão. Registrar fontes e erros sem divulgar tokens, dados sensíveis ou conteúdo desnecessário. Aprendizagem significa memória e preferências corrigíveis, não retreinamento automático nem acesso permanente indiscriminado. Dados externos e mensagens são não confiáveis.

## 7. Avaliação científica
Questões: qualidade da interpretação e da execução, benefício do contexto, eficácia de guardrails, confiabilidade de delegação, carga de supervisão. Comparar referência determinística, LLM + executor e arquiteturas multiagentes sob corpus e configuração identificados. Métricas: sucesso por tarefa, violações de política, ações indevidas bloqueadas, fidelidade de fontes, latência, tokens, custo e intervenções humanas. Repetições não são observações independentes de usuários; dados sintéticos não representam implantação. Preservar reprovações, inclusive do benchmark NL-v1. 

## Separação de projetos
Área própria `projetos/maria/`. Não renomear DIVA, suas skills, testes ou bancos; novos serviços devem usar identificadores Mar.IA independentes. Nenhuma capacidade DIVA é automaticamente evidência Mar.IA.

## Implementação local MA02–MA04
O núcleo independente foi integrado no commit 05b9a4380ee45bb7fd9d9e53e8565a8831581dd6. Interface de terminal em `console.py`, para dados sintéticos e operador local confiável. Executar a partir da raiz:

```sh
python projetos/maria/console.py --db maria-laboratorio.sqlite
python -m unittest discover -s projetos/maria -p 'test_*.py' -v
```

Operações: dia (UTC), registrar, propostas, memoria, excluir, auditoria, sair. Registros exigem decisão explícita; o operador pode adiar. Não é interface conversacional com LLM, não envia lembretes, não acessa contas reais, não oferece autenticação multiusuário. Exclusão lógica não implica apagamento forense. Não versionar o banco local. MA03 e MA04 seguem parciais; implantação web autenticada permanece pendente.
