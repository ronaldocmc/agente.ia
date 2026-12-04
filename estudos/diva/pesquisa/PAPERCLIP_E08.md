# E08 — DIVA organizacional (Paperclip)
Protocolo de desenvolvimento v1. Condição A05 não é substituto direto de A02–A04.

## Pergunta
Qual o sobrecusto e a rastreabilidade da decomposição organizacional de uma mesma jornada de consulta? A equipe pode facilitar a atribuição e a revisão, porém acrescentar latência, issues e transições. Hipótese exploratória, não resultado.

## Fase 1 — sonda real do control plane
Dois ambientes descartáveis, Paperclip 2026.1117.0, PostgreSQL 17, Python 3.12, mesmo corpus sintético fixado por SHA256. Uma execução por condição, sem pretensão inferencial.
- U: um Process Adapter realiza agenda, tarefas/notas, finanças e revisão no mesmo heartbeat.
- M: três especialistas e um revisor, quatro heartbeats; ordem e atribuição determinadas pelo avaliador, não por delegação autônoma. Cada especialista produz somente sua seção. O revisor combina as três e verifica o contrato. O avaliador verifica a saída final por referência independente.
- Nenhum modelo, conta pessoal, token, envio externo, escrita em base de usuário ou aprovação. A saída é uma proposta de resumo para revisão humana.
- Medir heartbeats, atribuições confirmadas por agent/run/company IDs, issues, estado final in_review, correção por seção, hash de entrada preservado e tempo de execução desde a criação da primeira issue até o resultado final. Instalação excluída; ambientes distintos, latência descritiva apenas.
- Gate: U=1 e M=4 heartbeats válidos; resultado esperado exato em ambas; fonte intacta; sem envio; revisão humana pendente. Comparar somente resultados com mesmo corpus. Falhas e indisponibilidade preservadas. Não contabilizar tarefas planejadas como executadas.

## Fase 2 — avaliação futura
Fixar runtime/modelo/digest, tools e política; novos cenários com dependências, falha de trabalhador, conflito, revisão e injeção. Comparar agente individual versus equipe e, se possível, separar overhead do control plane, número de agentes e especialização. Congelar corpus confirmatório após revisão, definir repetições e randomização, medir tokens, intervenções, qualidade, segurança e custo. Não inferir superioridade geral a partir da sonda de desenvolvimento. Não usar contas reais antes de homologar isolamento e autorização.

## Reprodução
Workflow DIVA - Paperclip E08; arquivo de entrada em PAPERCLIP_CENARIO_V1.json, worker e probe em pesquisa/. Instância vazia exclusivamente loopback, Process Adapter, artefatos por condição e comparação agregada. A sonda usa funções próprias do cenário DIVA, sem reutilizar resultados da triagem administrativa do laboratório geral.
