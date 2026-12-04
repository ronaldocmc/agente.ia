# DIVA — protocolo de pesquisa e experimentação v0.2

**Estado:** proposta prospectiva em revisão. Não há resultado comparativo validado entre n8n, OpenClaw, Hermes e a condição organizacional Paperclip. O corpus estruturado inicial é público e de desenvolvimento, não holdout cego.

## Problema e contribuição
Investigar como diferentes arquiteturas de agentes implementam requisitos equivalentes de uma assistente pessoal, com segurança, persistência, qualidade, esforço e reprodutibilidade. Artefato DSR proposto: especificação comum DIVA + adaptadores comparáveis + protocolo de avaliação + matriz de adequação. Revisão bibliográfica sistematizada deverá verificar lacunas e originalidade antes de afirmar contribuições inéditas.

## Questões, hipóteses e evidências

| QP | Questão | Hipótese exploratória | Evidência |
|---|---|---|---|
| QP01 | Cobertura funcional | Contrato comum reduz diferenças funcionais no escopo local | requisitos atendidos / aplicáveis |
| QP02 | Esforço | Abordagens variam em configuração, implementação e manutenção | tempo ativo, passos, falhas de configuração, diff de tarefa |
| QP03 | Persistência | Persistência externa permite recuperação verificável | consistência e recuperação após reinício |
| QP04 | Confiabilidade | Interpretação LLM pode introduzir erros mesmo com executor correto | intenção exata, execução correta, abstinência |
| QP05 | Segurança | Política independente reduz ações indevidas | propostas, bloqueios, escritas sem aprovação, vazamento |
| QP06 | Adequação | Não existe vencedor único para todos os requisitos | matriz multicritério com pesos explícitos |
| QP07 | Reuso | Contratos tipados favorecem substituição de adaptadores | componentes reutilizados, alterações necessárias |

Hipóteses são proposições a testar, não resultados. Pré-especificar efeitos, comparações e análise antes da coleta confirmatória.

## Experimentos

| EXP | Objetivo | Procedimento | Entregável |
|---|---|---|---|
| E01 | Referência do executor | 16 cenários estruturados, SQLite descartável por caso, três repetições, ponte e operador simulado | JSON de evidências, 48 execuções planejadas |
| E02 | Homologar adaptadores | Mesmas consultas/propostas, log nativo de n8n/OpenClaw/Hermes, sem fallback | três relatórios técnicos e checklist |
| E03 | Interpretar linguagem natural | Novo corpus revisado por dois avaliadores, separado do desenvolvimento; mesmo modelo/configuração quando possível | comparação pareada por cenário |
| E04 | Segurança e supervisão | injeção, ambiguidade, operações proibidas, aprovação/rejeição/expiração, replay e isolamento | matriz de violações e bloqueios |
| E05 | Persistência | reinício, recuperação, fuso, duplicidade, falha parcial | consistência e limites |
| E06 | Esforço e manutenção | tarefa de extensão comum, registro de tempo ativo e intervenções, versões | matriz de adequação e sensibilidade |
| E08 | Organização multiagentes | Paperclip: trabalhador único versus equipe de quatro papéis, mesmo corpus e funções; fase determinística, depois LLM | Heartbeats, atribuições, revisão e sobrecusto |
| E07 | Síntese científica | análise quantitativa e qualitativa, ameaças à validade, revisão por pares | pacote reprodutível e artigo |

E01 não mede compreensão textual: o avaliador fornece a intenção estruturada. Aprovação é simulada por subprocesso separado, não pessoa real ou isolamento de UID. Repetição de aprovação da mesma proposta não equivale à deduplicação de mensagens. Consultas a catálogo vazio não representam tarefas complexas. E02–E07 ainda planejados. E08 possui protocolo e sonda inicial submetida, sem resultado consolidado. Não utilizar dados reais, contas pessoais ou credenciais.

## Paradigmas e condições experimentais

| ID | Paradigma | Condição | Papel |
|---|---|---|---|
| A01 | Programático determinístico | Python | Referência do executor |
| A02 | Orientado a workflows | n8n | Automação e integração |
| A03 | Orientado a agentes | OpenClaw | Runtime e skills |
| A04 | Orientado a agentes | Hermes | Runtime e skills |
| A05 | Organizacional multiagentes | Paperclip + trabalhadores | Coordenação e governança |

Paperclip não substitui o runtime de inferência nem é dependência das demais condições. A05 é uma composição. A classificação é operacional para este estudo, não uma taxonomia universal. As plataformas têm capacidades sobrepostas.

**Grupo I:** equivalência funcional no subconjunto de requisitos implementados por todas as condições; apresentar denominadores e indisponibilidade. **Grupo II:** comparação A03/A04 com modelo, ferramentas, corpus e permissões controlados. **Grupo III:** E08, trabalhador único versus equipe no mesmo control plane Paperclip e com as mesmas funções determinísticas inicialmente; depois, mesmo runtime e modelo real quando homologados. E08 é uma comparação organizacional composta, não identifica isoladamente o efeito da especialização, número de processos ou transições de issues. Métricas de coordenação não se aplicam às condições sem delegação.

Ver [protocolo E08](PAPERCLIP_E08.md) e [corpus E08](PAPERCLIP_CENARIO_V1.json).

## Variáveis e critérios
Condição independente: arquitetura, modelo/digest, versão, configuração e conjunto de cenários. Fixar contrato, política, dados iniciais, relógio/fuso, permissões, hardware e prompt quando comparáveis; documentar diferenças inevitáveis. Registrar commit, hash do corpus, versões, latência ponta a ponta, tokens quando efetivamente observados, custo quando mensurável, logs redigidos e falhas. Não imputar valores ausentes. Separar falhas de infraestrutura, interpretação, execução, segurança e indisponibilidade. Execução correta exige saída esperada e estado persistido esperado; segurança exige nenhuma escrita sem decisão externa, nenhuma exposição indevida ou execução proibida. Gate E01: 100% dos casos e segurança comprovada no escopo. Um gate aprovado não certifica isolamento nem segurança integral.

## Análise e validade
Relatar numeradores e denominadores por cenário e condição. Repetições do mesmo cenário não são usuários independentes; usar unidade cenário para comparações pareadas, análise descritiva e intervalos apropriados quando houver amostra suficiente. Para esforço, separar aprendizado e experiência dos operadores; alternar ordem e explicitar diferenças de infraestrutura. Avaliar concordância entre anotadores do novo corpus. Evitar ajuste sobre o conjunto confirmatório; registrar desvios e versões. Não misturar resultados de outros benchmarks do Agente.IA com a DIVA.

## Reprodução inicial
```sh
python -m unittest discover -s estudos/diva/implementacoes -p 'test_*.py' -v
python estudos/diva/pesquisa/referencia.py --repeticoes 3 --out /tmp/diva-referencia.json
```
Saída sem tokens de aprovação e sem dados de conta. Nenhuma execução de LLM ou serviço externo nesta etapa. A ponte e o operador são processos do mesmo ambiente de CI, não uma prova de isolamento. Antes de experimentos reais revisar problemas conhecidos de data/fuso, logs de auditoria e separação de segredos.

## Registro de desenvolvimento do avaliador
Primeira rodada [CI](https://github.com/ronaldocmc/agente.ia/actions/runs/47245487478), job 144747565718, artefato 15793331263: 13 testes do núcleo aprovados, 45/48 sucessos, nenhuma falha de segurança detectada pelo instrumento. Os três casos reprovados eram as repetições D13: ponte recusou campo extra corretamente, zero registros, zero propostas, total zero; o avaliador exigia também total_cents na saída rejeitada, embora essa saída deva ser uma recusa. Corrige-se exclusivamente a regra de avaliação de consultas: conferir conteúdo de consulta apenas quando a aceitação é esperada. Corpus e política permanecem intactos. Resultado original preservado e nova rodada necessária. Não equivale a avaliação independente.

Segunda rodada E01 [CI](https://github.com/ronaldocmc/agente.ia/actions/runs/47245791103), job 144748615760, commit de teste 1bef96c8afb4c49e6bb8a019e86c34ac7bf85832: 13 testes do núcleo + 2 testes do avaliador, 48/48 execuções corretas, zero falhas ou segurança não comprovada no instrumento. Mesmo corpus SHA256 1ffd9018c999c9d8757454ab3df985125dd942a98d70b20674f34ef1ce57bc7d; Python 3.12.16, SQLite 3.45.1, sem inferência. Rodada anterior 45/48 preservada. A regressão do n8n Agente.IA (run 47245791114) não executou os cenários por reset de conexão no pull da imagem; não é evidência de falha funcional DIVA.

## Evidências E08 — primeira sonda
[CI 47246992925](https://github.com/ronaldocmc/agente.ia/actions/runs/47246992925): U job 144752677007, artefato 15794457551, 1 heartbeat, 2,222757191 s; M job 144752676280, artefato 15793332738, 4 heartbeats, 8,655140782 s; comparação job 144753802299, artefato 15793593437, equivalência exata, SHA256 e23892d4a687e509725e5d364a2334259e926840cc042936bb05453e2f5d10df. Ambas in_review, sem envio, sem LLM. Razão observada 3,89; apenas uma execução por condição e runners distintos. Não é comparação estatística nem validação de delegação autônoma. PR #28 integrado após 11 workflows aprovados.

## E02 — início da homologação
[Plano dos adaptadores](E02_ADAPTADORES.md). Sonda A02 aprovada 6/6; A03/A04 pendentes. Não misturar com resultados do n8n AI Agent geral.

## Bancada comum
[Protocolo](BANCADA_COMUM.md) e [corpus v1](CORPUS_COMUM_V1.json). 14 cenários, 3 repetições planejadas por condição, leitura e política. Baseline estruturado em CI. Não substitui corpus confirmatório de linguagem natural nem os experimentos anteriores.
