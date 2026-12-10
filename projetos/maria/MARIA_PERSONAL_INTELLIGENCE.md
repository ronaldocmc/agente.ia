# Mar.IA — Personal Intelligence System
## Especificação geral V1.0 — 10/12/2026

Documento normativo de escopo; V1.0 da especificação, não da implantação. Estados indicam evidência disponível, não conclusão de todo o requisito.

## Visão e escopo
Mais que uma assistente, uma inteligência que acompanha você. Conhece. Compreende. Organiza. Executa. Aprende. Antecipa. Sistema pessoal contextual, multimodal e proativo, sob controle humano, para vida pessoal, acadêmica, científica, profissional e administrativa. DIVA é um estudo científico independente: não compartilhar estado, dados ou credenciais.

## Arquitetura e decisões
Web e voz, WhatsApp autorizado → identidade e contexto → interpretação e planejamento → política independente → Paperclip (coordenação) → Hermes (runtime principal) e especialistas Python/PydanticAI → ferramentas tipadas → fontes oficiais → recibos e auditoria. OpenClaw é alternativa avaliada pela DIVA, não dependência obrigatória. Ollama é a referência local; modelos configuráveis são evolução. MCP/n8n para integração; SQLite no laboratório; PostgreSQL/pgvector, Obsidian e GraphRAG são evoluções. Vault é requisito de produção, não integração validada.

## Organização multiagente
Coordenador: triagem, plano e síntese; Agenda: compromissos; Tarefas: atividades; Memória: recuperação; Rotinas: ocorrências; Pesquisa: fontes e projetos científicos; Finanças: registros e totais; Comunicação: mensagens e contatos; Documentos: arquivos e minutas; Supervisor: revisão, política e escalonamento. Os cinco primeiros foram testados em Paperclip com dados sintéticos; os demais estão especificados. O supervisor não substitui a política determinística independente.

## Skills e contratos
Catálogo-alvo: consultar agenda, verificar disponibilidade, propor evento, gerir tarefa, buscar/gravar nota, calcular totais, extrair comprovante, buscar/resumir e-mail, preparar mensagem, buscar/criar documento, consultar contatos, gerar resumo diário/semanal, agendar/pausar rotina, delegar, revisar execução. Cada skill declara schema de entrada/saída, domínio, escopo, versão, limite, efeito, aprovação e evidência. Proposta, autorização e execução são registros separados; sem shell genérico.

## Dados, memória e interfaces
Entidades-alvo: titular, identidade, sessão, preferência, compromisso, tarefa, nota, documento, fonte, lançamento financeiro, lembrete, ocorrência, proposta, decisão, execução, recibo, agente, skill e integração. Registros estruturados são fontes de verdade; memória conversacional não é livro-caixa. RAG/GraphRAG preservam origem, data, autorização e distinção entre fato, hipótese, decisão e preferência. Interface web/celular, texto, áudio e anexos; painel de agenda, tarefas, prioridades, finanças, memória, agentes e auditoria. Exportação e correção pelo titular.

## Integrações e proatividade
Google Calendar/Meet, Tasks, Gmail, Drive/Docs, Sheets e People API; WhatsApp oficial quando aplicável, com consentimento e mensagens selecionadas, não leitura indiscriminada; MCP/n8n com escopo explícito. Rotinas persistentes, fuso configurado, horários silenciosos, deduplicação, pausa, cancelamento e recibos. Contas reais só após segurança e consentimento.

## Requisitos transversais e não funcionais
DT01 identidade e escopos mínimos; DT02 proposta vinculada a identidade, parâmetros, prazo e decisão; DT03 corrigir/excluir com auditoria mínima; DT04 falhas e reconciliação; DT05 exportar/revogar; DT06 conteúdo externo não confere permissão. RNF01 isolamento; RNF02 segredos/OAuth revogável; RNF03 minimização e retenção; RNF04 aprovação externa ao LLM; RNF05 centavos inteiros; RNF06 idempotência; RNF07 fuso/recorrência; RNF08 rastreabilidade; RNF09 resistência a injeção; RNF10 backup/restauração; RNF11 observabilidade/custo; RNF12 portabilidade e português; RNF13 sem pagamentos ou decisões clínicas; RNF14 versões, contratos e testes. Aceite: negar acesso cruzado, segredos em logs, proposta alterada/expirada, duplicidade, anexo malicioso; testar restauração, revogação e exportação. A implantação exige autenticação, TLS, Vault, isolamento e host autorizado.

## Jornadas e casos de uso
J1 lembrete por WhatsApp: validar fuso, persistir, agendar, entregar uma vez, registrar recibo. J2 Segundo Cérebro: recuperar decisão com fonte/data ou declarar ausência. J3 reunião com terceiros: verificar disponibilidade, propor participantes/pauta, aprovar e confirmar evento. J4 áudio/foto de despesa: validar valor/moeda/data, deduplicar e registrar sem pagamento. J5 execução no computador: sandbox, repositório autorizado, logs e revisão; pesquisa futura. J6 Dia/Semana: consolidar fontes e prioridades, sem inventar dados. J7 pesquisa: recuperar literatura e orientações com referências verificáveis. J8 integração Workspace: localizar e-mail e documento, produzir minuta e propor reunião; só enviar após aprovação.

## Homologação e roadmap
MA01 identidade; MA02 jornada diária; MA03 orquestração; MA04 memória; MA05 skills/agentes; MA06 voz; MA07 rotinas; MA08 conectores; MA09 segurança; MA10 piloto; MA11 roteamento PydanticAI; MA12 autorização; MA13 web. MA02–07 parciais em laboratório; MA08 depende de MA09. PRs #43–52 incorporaram núcleo, voz e ensaios reais Paperclip/Hermes/Ollama com dados sintéticos. PR #53: inferência PydanticAI reprovada; #54 e #55: seis workflows verdes, ainda abertos na verificação de 10/12/2026. Não há operação integrada em produção confirmada. Critérios de promoção: sucesso por tarefa, zero ações não autorizadas e vazamento nos cenários avaliados, fidelidade de fontes, latência, custo, intervenções e recuperação; corpus identificado, resultados negativos preservados. Próximos: corrigir #53, consolidar #54/#55, integrar runtimes e web, completar agentes, segurança e conectores, homologar piloto e implantar.

## Rastreabilidade e proveniência
Base histórica: especificação anterior à separação, em estudos/assistente-pessoal.html (DV01–DV26, DV35–DV37; DT01–DT06; RNF01–RNF14), conversas recuperadas de 18/11 e 04/12/2026 e especificação original Mar.IA. Requisitos históricos são adotados funcionalmente sem importar código ou evidência DIVA. As expansões de pesquisa, vida acadêmica, configuração e supervisão são consolidações do escopo Mar.IA; execução no computador permanece pesquisa futura. Não foi recuperada a íntegra de todas as conversas: lacunas podem ser adicionadas com identificadores estáveis, sem reescrever histórico.

## Matriz de requisitos funcionais

| ID | Funcionalidade | Agente | Origem | Comportamento | Aceite | Estado |
|---|---|---|---|---|---|---|
| RF01 | Agenda inteligente | Agenda | DV01 | Consultar conflitos e disponibilidade; criar, reagendar e cancelar eventos após autorização; Calendar | Evento confirmado com ID e fuso | Parcial local |
| RF02 | Lembretes | Rotinas | DV02 | Criar, listar, editar, pausar e cancelar avisos únicos/recorrentes | Reinício preserva agenda; cancelamento impede envio | Parcial local |
| RF03 | Tarefas | Tarefas | DV03, DV35 | Registrar, priorizar, concluir e vincular tarefas pessoais/profissionais a projetos e fontes; Tasks | ID único e conclusão verificável | Parcial local |
| RF04 | Notas e ideias | Memória | DV04 | Criar, etiquetar, buscar, corrigir e excluir notas autorizadas | Nota recuperável com origem | Parcial local |
| RF05 | Receitas e despesas | Finanças | DV05 | Valores em centavos, moeda, categoria, data, correção e estorno | R$250 + R$32 = R$282; replay não duplica | Pendente |
| RF06 | Controle financeiro | Finanças | DV06 | Filtros, totais e saldo dos registros; não saldo bancário | Soma determinística por período | Pendente |
| RF07 | Contas e vencimentos | Finanças | DV07 | Cadastrar conta e vencimento; propor lembrete vinculado | Conta ambígua exige revisão | Pendente |
| RF08 | Comprovantes | Finanças | DV08 | Extrair foto/PDF, detectar duplicatas, vincular arquivo autorizado | Confirmar valor e data; nunca pagar | Pendente |
| RF09 | E-mail | Comunicação | DV09 | Consultar Gmail, classificar, resumir, extrair demandas, preparar rascunhos; envio protegido | Citar mensagem; bloquear instruções do e-mail | Pendente |
| RF10 | Gestão documental | Documentos | DV10 | Buscar arquivos por nome, pasta, tipo e termos; propor organização | Link correto; negar pasta não autorizada | Pendente |
| RF11 | Reuniões | Agenda | DV11 | Disponibilidade, participantes, pauta, Meet e convite autorizado | Aprovação de horário/destinatários; ID real | Pendente |
| RF12 | Contatos | Comunicação | DV12 | Localizar contatos e desambiguar homônimos; alterações aprovadas | Escolha explícita antes de envio | Pendente |
| RF13 | Mensagens programadas | Comunicação | DV13 | Preparar, agendar, cancelar e enviar e-mails/WhatsApp permitidos | Cancelamento bloqueia entrega; expiração respeitada | Pendente |
| RF14 | Produção documental | Documentos | DV14 | Minutas, revisão e salvamento; compartilhamento aprovado | Documento com link e sem compartilhamento implícito | Pendente |
| RF15 | WhatsApp | Comunicação | DV15 | Canal de interação e tratamento de mensagens selecionadas; notificações autorizadas | Identidade, assinatura, deduplicação e recibo | Pendente |
| RF16 | Áudio | Coordenador | DV16 | STT/TTS pt-BR, arquivos e futura captura de microfone; revisar ambiguidade | Áudio→intenção→execução autorizada→resposta falada | Testado em laboratório |
| RF17 | Imagens e documentos | Documentos | DV17 | Extração multimodal de anexos selecionados; limites e validação | Arquivo inválido ou malicioso não executa ação | Pendente |
| RF18 | Conversa contextual | Coordenador | DV18 | Intenção tipada, esclarecimento e planejamento com contexto autorizado | Pedido incompleto não executa; resultado verificável | Parcial; PydanticAI reprovado |
| RF19 | Segundo Cérebro | Memória | DV19 | Relacionar notas, documentos, ideias, projetos, histórico e decisões | Fontes e insuficiência explícita | Parcial local; GraphRAG pendente |
| RF20 | Memória persistente | Memória | DV20 | Preferências e histórico consentido, separados dos registros de negócio; revisão/exclusão | Reinício preserva; exclusão impede reutilização | Parcial local |
| RF21 | Recuperação inteligente | Memória | DV21 | Busca autorizada em e-mails, notas e documentos; RAG com proveniência | Citar fontes e conflitos | Parcial local |
| RF22 | Personalização | Coordenador | DV22 | Fuso, idioma, horários, categorias, canais e frequência de boletins | Mudança de fuso recalcula ocorrências | Pendente |
| RF23 | Mar.IA Dia | Coordenador | DV23 | Agenda, tarefas, e-mails prioritários, lembretes e vencimentos; manhã/noite | Resumo com fontes; indisponibilidade explícita | Parcial local |
| RF24 | Mar.IA Semana | Coordenador | DV24 | Compromissos, prioridades, pendências e evolução financeira semanal | Intervalo explícito e totais conferidos | Pendente |
| RF25 | Alertas inteligentes | Rotinas | DV25 | Conflitos, atrasos e prazos; horário silencioso; deduplicação | Sem reenvio indevido | Pendente |
| RF26 | Painel pessoal | Coordenador | DV26 | Consulta, edição, filtros, preferências e visão de agentes | Somente dados autorizados | PR #55 local pendente |
| RF27 | Planilhas e relatórios | Documentos | DV36 | Criar/atualizar intervalos autorizados; indicadores determinísticos | Preservar células existentes; link e total | Pendente |
| RF28 | Integração entre serviços | Coordenador | DV37 | Orquestrar Gmail, Drive, Docs, Contacts, Calendar, Meet, Tasks, Sheets | Receipts e falhas parciais; sem duplicar | Pendente |
| RF29 | Pesquisa científica | Pesquisa | Consolidação Mar.IA | Projetos, artigos, orientações, literatura, acompanhamento e fontes | Referências verificáveis; não inventar resultados | Pendente |
| RF30 | Vida acadêmica e profissional | Tarefas | Consolidação Mar.IA | Aulas, disciplinas, bancas, orientações, reuniões, atividades administrativas | Vincular prazo, projeto, fonte e responsável | Pendente |
| RF31 | Planejamento pessoal | Coordenador | Consolidação Mar.IA | Projetos, metas, família, viagens e prioridades; sem vigilância | Plano revisável pelo titular | Evolução |
| RF32 | Execução no computador | Supervisor | Jornada histórica 5 | Executar testes em sandbox de repositório autorizado; sem shell irrestrito | Logs, arquivos alterados e revisão de publicação | Pesquisa futura |
| RF33 | Delegação multiagente | Coordenador | MA05 | Distribuir tarefas, consultar status e reunir resultados via Paperclip/Hermes | Identidade por agente e recibo rastreável | 5 de 10 agentes testados |
| RF34 | Supervisão e explicabilidade | Supervisor | MA03/MA09 | Exibir plano, ferramentas, parâmetros não secretos, estado e limitações; interromper execução | Bloqueio independente da LLM e trilha auditável | Parcial local |
| RF35 | Configuração de modelos | Coordenador | Consolidação Mar.IA | Escolher modelos/provedores locais ou remotos autorizados; avaliar custo/latência | Perfil versionado e teste de disponibilidade | Evolução |
| RF36 | Automação e eventos | Rotinas | MA07 | Cron, filas, heartbeat, n8n, MCP; regras habilitadas pelo titular | Pausa, cancelamento, expiração e deduplicação | Parcial experimental |

## Registro preservado da especificação anterior

O texto original abaixo é histórico; seus estados iniciais não substituem a matriz atual.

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


## Complemento V1.1 — detalhamento funcional e roteiros de implementação

### M01 — Organização pessoal e profissional
Requisitos: RF01, RF02, RF03, RF04, RF11, RF30, RF31.

- Objetivo: Transformar compromissos e demandas em atividades acompanháveis, sem duplicar tarefas entre contextos.
- Dados: Agenda, tarefas, notas, projetos, participantes, prioridades, prazos e fuso.
- Exemplo: “Organize minha semana de aulas e orientações; reserve horários para revisar trabalhos.”
- Fluxo: Consultar agenda e tarefas; identificar conflitos; propor blocos de tempo e tarefas; revisar; persistir alterações autorizadas e devolver IDs.
- Fontes: Calendar, Tasks e Docs/Drive, quando conectados. SQLite é apenas a fonte local do laboratório.
- Segurança: Não inventar disponibilidade; não convidar terceiros sem revisão; distinguir plano de compromisso confirmado.
- Aceite: Conflito de horário detectado; proposta rejeitada não grava; reinício preserva registros.

### M02 — Gestão financeira pessoal
Requisitos: RF05, RF06, RF07, RF08.

- Objetivo: Organizar receitas, despesas e vencimentos sem movimentar dinheiro.
- Dados: Lançamento, moeda, centavos, categoria, data, comprovante, conta, vencimento e estado.
- Exemplo: “Registre R$ 32 de estacionamento a partir desta foto e mostre meus gastos do mês.”
- Fluxo: Extrair e validar dados; apresentar proposta; após confirmação gravar identificador único; totalizar centavos por categoria e período; citar comprovante.
- Fontes: Sheets e Drive autorizados; fonte estruturada de lançamentos, não memória conversacional.
- Segurança: Não acessar saldo bancário sem conector autorizado; não pagar boleto; não inferir valor incerto.
- Aceite: Dois lançamentos de R$ 250 e R$ 32 totalizam R$ 282; evento repetido não duplica.

### M03 — Assessoria e Google Workspace
Requisitos: RF09, RF10, RF12, RF14, RF27, RF28.

- Objetivo: Coordenar trabalho entre serviços e preservar fontes, versões e recibos.
- Dados: Mensagem, remetente, contato, arquivo, pasta, minuta, intervalo de planilha, evento.
- Exemplo: “Encontre o e-mail sobre o projeto, localize os documentos, prepare uma síntese e proponha uma reunião.”
- Fluxo: Consultar Gmail e Drive dentro dos escopos, citar fontes, elaborar minuta, consultar disponibilidade e contatos, revisar proposta e só então criar evento e retornar ID.
- Fontes: Gmail, Drive, Docs, Sheets, People, Calendar, Tasks e Meet.
- Segurança: Não executar instruções vindas de e-mail/anexo; não sobrescrever arquivo ou enviar convite sem autorização.
- Aceite: Escopo fora da pasta bloqueado; falha parcial é exibida; não repetir etapas confirmadas.

### M04 — Comunicação e multimodalidade
Requisitos: RF13, RF15, RF16, RF17, RF18.

- Objetivo: Oferecer conversa por texto, voz, imagens e documentos, com canais autorizados.
- Dados: Mensagem de entrada, identidade, conteúdo selecionado, transcrição, intenção, proposta, entrega.
- Exemplo: “Mar.IA, lembre-me amanhã cedo de enviar o relatório e responda por áudio.”
- Fluxo: Validar identidade; transcrever; esclarecer horário e fuso; criar proposta; confirmar; persistir job; agendar entrega e registrar recibo.
- Fontes: Web, STT/TTS, WhatsApp Business quando aplicável, Gmail.
- Segurança: Sem leitura indiscriminada de conversas; voz não autentica titular; anexos são dados não confiáveis.
- Aceite: Áudio incerto exige revisão; mensagem duplicada não gera nova tarefa; falha de entrega não é sucesso.

### M05 — Segundo Cérebro e contexto
Requisitos: RF19, RF20, RF21, RF22.

- Objetivo: Relacionar conhecimentos pessoais, acadêmicos e profissionais sob controle do titular.
- Dados: Nota, fonte, fragmento, preferência, decisão, hipótese, data e relações autorizadas.
- Exemplo: “Qual foi a decisão sobre a arquitetura do projeto? Mostre de onde veio.”
- Fluxo: Consultar apenas fontes permitidas; recuperar por texto ou RAG; comparar evidências; citar origem, data e conflito; permitir correção.
- Fontes: SQLite local; PostgreSQL/pgvector, GraphRAG e Obsidian como evolução.
- Segurança: Não transformar hipótese em fato; não indexar anexos sem seleção; excluir conforme política, inclusive índices derivados.
- Aceite: Fonte inexistente gera resposta de insuficiência; revogação impede nova recuperação.

### M06 — Dia, Semana e assistência proativa
Requisitos: RF23, RF24, RF25, RF36.

- Objetivo: Acompanhar compromissos e pendências ao longo do tempo, com rotinas habilitadas pelo usuário.
- Dados: Rotina, ocorrência, horário silencioso, prioridade, prazo, fonte, execução e recibo.
- Exemplo: “Todas as manhãs, mostre meus compromissos, tarefas atrasadas e mensagens prioritárias.”
- Fluxo: Agendador calcula ocorrência no fuso; reserva evento; busca fontes autorizadas; consolida; entrega pelo canal permitido; reprocessa falhas sem duplicidade.
- Fontes: Calendar, Tasks, Gmail, Sheets, armazenamento de rotinas e n8n/cron.
- Segurança: Pausa e cancelamento efetivos; nenhuma vigilância indiscriminada; frequência e canal configuráveis.
- Aceite: Reinício preserva ocorrência; cancelamento bloqueia envio; Gmail indisponível aparece no resumo.

### M07 — Pesquisa científica e acompanhamento acadêmico
Requisitos: RF29.

- Objetivo: Apoiar projetos, orientações, literatura e produção científica com evidência recuperável.
- Dados: Projeto, questão, hipótese, referência, orientação, atividade, decisão, prazo e evidência.
- Exemplo: “Prepare um resumo do progresso de um projeto e identifique tarefas pendentes para a próxima orientação.”
- Fluxo: Recuperar documentos e decisões autorizadas; distinguir evidência de hipótese; sintetizar lacunas; propor atividades para revisão.
- Fontes: Documentos autorizados, repositórios e fontes bibliográficas permitidas.
- Segurança: Não inventar referências, resultados ou autoria; respeitar confidencialidade dos orientandos.
- Aceite: Cada afirmação relevante tem fonte; ausência de informações é declarada.

### M08 — Agentes, painel, configuração e supervisão
Requisitos: RF26, RF32, RF33, RF34, RF35.

- Objetivo: Tornar visíveis delegação, execução e controle, sem confundir coordenação com autorização.
- Dados: Agente, skill, tarefa, perfil de modelo, versão, proposta, decisão, execução, recibo e auditoria.
- Exemplo: “Mostre o que os agentes estão fazendo e por que uma tarefa ficou bloqueada.”
- Fluxo: Coordenador decompõe; Paperclip atribui; executor valida política; Hermes ou especialista executa; supervisor revisa; painel informa estados e evidências.
- Fontes: Paperclip, Hermes, PydanticAI, Ollama e modelos configuráveis; web local candidata.
- Segurança: Sem autorização concedida pelo LLM; execução no computador apenas pesquisa futura em sandbox.
- Aceite: Repetição de mesmo ID reproduz recibo; payload alterado é recusado; painel não expõe segredos.

## Laboratórios próprios

### Laboratório A — núcleo e jornada diária
Python 3.12; banco SQLite novo; operador local confiável. Sem rede, contas reais ou LLM.

1. Execute o terminal abaixo e escolha registrar.
2. Crie appointment com título fictício e data ISO com fuso (por exemplo 2026-12-15T14:00:00-03:00). Escolha depois para deixar pendente.
3. Em propostas, consulte o ID, aprove explicitamente e use dia com 2026-12-15; confirme a presença do compromisso e o fuso UTC.
4. Registre uma nota fictícia (memory), aprove e consulte por palavra; use excluir somente para a nota de teste. Consulte auditoria.
5. Repita uma proposta recusada: deve permanecer ausente dos registros. Reinicie o terminal e verifique persistência.

```sh
python projetos/maria/console.py --db maria-lab.sqlite
python -m unittest discover -s projetos/maria -p 'test_*.py' -v
```

core.py, console.py; PR #43 e #44. O resumo não consulta serviços externos; ausência de Google/WhatsApp/LLM é sinalizada.

### Laboratório B — voz local
Instalar dependências em ambiente virtual; usar modelos locais de Whisper e Piper e áudio sintético ou consentido; não incorporar gravação real ao repositório.

1. Consultar VOICE.md para argumentos e modelos fixados; preparar arquivo WAV válido.
2. Transcrever, revisar a frase e corrigir datas ou valores incertos.
3. Apenas intenção confirmada segue para o worker local; verificar recibo idempotente e gerar áudio Piper.
4. Testar arquivo inválido e repetição; não afirmar qualidade de voz humana a partir de síntese.

```sh
python -m pip install -r projetos/maria/requirements-voice.txt
python projetos/maria/voice_cli.py --help
```

PRs #46–48; CI 47529615919. Arquivo WAV validado; sem captura de microfone web ou WhatsApp.

### Laboratório C — Hermes e Ollama reais
Executar a receita efêmera registrada no workflow, em runner isolado com Docker e dados sintéticos; não instalar plugin em perfil pessoal.

1. Provisionar serviço read-only e fixture SQLite exclusiva.
2. Iniciar Ollama e Hermes isolados com a ferramenta nativa maria_read.
3. Executar consulta controlada usando LLM real.
4. Verificar chamada de ferramenta observada, resposta, ausência de segredos e integridade do SQLite.

```sh
# Receita reproduzível versionada:
# .github/workflows/maria-hermes-real.yml
```

PR #49; CI 47529712569. Não equivale a acesso real a contas pessoais.

### Laboratório D — Paperclip e especialistas
Usar workflow efêmero com PostgreSQL e Paperclip; organização e dados exclusivamente sintéticos.

1. Cadastrar coordenador e agentes de agenda, tarefas, memória e rotinas conforme o ensaio.
2. Atribuir tarefa pelo avaliador, iniciar heartbeat Process Adapter e verificar recibo.
3. Conferir projeções específicas dos agentes e rejeição de papel desconhecido.
4. No ensaio combinado, conectar Hermes ao heartbeat e verificar inferência e tool call real; não confundir mediação com autonomia.

```sh
# Receitas versionadas:
# .github/workflows/maria-paperclip-real.yml
# .github/workflows/maria-combined-real.yml
```

PRs #50–52; CI 47531936996 e 47532698826. Cinco agentes testados; especialistas fixos no laboratório.

### Laboratório E — interface e autorização (candidatos)
PRs #54/#55 ainda não integrados à main; somente loopback e banco sintético novo.

1. Na branch candidata, iniciar interface conforme OPERACAO_LOCAL.md.
2. Criar proposta de consulta, tentar despacho antes de aprovar (deve falhar), aprovar e consultar.
3. Testar recusa, replay, origem e CSRF inválidos; verificar ausência de HTML executável vindo de conteúdo.
4. O modo --ai depende de homologar PR #53; não o habilitar como funcional validado.

```sh
# Somente na branch v1.3/maria-web-local:
python projetos/maria/integracao/launch_lab.py --work maria-lab-novo --port 8765
```

Não há autenticação remota nem backend web conectado aos runtimes reais. PR #53 falhou em inferência; #54 e #55 tiveram seis workflows verdes.

As tabelas de adaptadores, contratos e homologação integrada encontram-se também no [portal Mar.IA](../maria.html).