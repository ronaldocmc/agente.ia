# Plano do artigo DIVA

## Título provisório
Engenharia de Agentes de Inteligência Artificial: Avaliação Comparativa de Paradigmas Arquiteturais de Implementação a partir do Estudo de Caso DIVA

## Estrutura e entregáveis
1. Introdução: problema, motivação, lacuna verificável, objetivos e contribuições.
2. Fundamentação: agentes, workflows, arquiteturas híbridas, memória e supervisão; definições operacionais.
3. Trabalhos relacionados: protocolo de busca e seleção em bases científicas, extração por arquitetura, avaliação, segurança e replicabilidade. Sem alegar ineditismo antes da revisão.
4. Metodologia: DSR (proposta), artefato, requisitos, ciclo de construção e avaliação; desenho experimental, questões e hipóteses.
5. Artefato DIVA: contrato, implementações, limites e mecanismos comuns.
6. Experimentos: configuração, dataset, critérios de avaliação e reprodutibilidade.
7. Resultados: tabelas por cenário, métricas e evidências; preencher apenas após execução e revisão.
8. Discussão: trade-offs, matriz de adequação, implicações para engenharia e limites.
9. Ameaças à validade: constructo, interna, externa e conclusão; estratégias de mitigação.
10. Conclusão: responder questões com evidência e apresentar trabalhos futuros.

## Produtos científicos previstos
C01 especificação; C02 protocolo; C03 benchmark; C04 matriz de adequação; C05 pacote aberto reproduzível. Contribuições candidatas dependem da revisão bibliográfica e dos resultados.

## Rastreabilidade
QP01→E01/E02; QP02→E06; QP03→E05; QP04→E03; QP05→E04; QP06→E06/E08/E07; QP07→E02/E06/E08. Ver [protocolo](PROTOCOLO.md). Não preencher resumo com alegações de desempenho antes de validar evidências. A Mar.IA é projeto integrador distinto; não confundir experimentos ou produtos.

## Comparações arquiteturais
A01 Python (baseline), A02 n8n, A03 OpenClaw, A04 Hermes e A05 Paperclip + trabalhadores. A05 avalia organização, não substituição do runtime. Comparações limitadas a requisitos equivalentes e condições efetivamente executadas. E08 testa trabalhador único versus equipe; fase inicial Process Adapter real sem LLM e sem delegação autônoma. Métricas adicionais: atribuição correta, conclusão de dependências, qualidade e revisão, intervenções, latência e rastreabilidade. [Protocolo E08](PAPERCLIP_E08.md).
