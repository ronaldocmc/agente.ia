# V1.1 — Conhecimento e decisão (EV03–EV05)

## Alterações efetivas
- Inventário de 224 páginas de fichas: 223 fichas canônicas e um redirecionamento legado OpenClaw. Google Docs e Drive agora têm entidades, relações de integração documentadas e entradas de busca.
- Grafo: 492 nós e 679 arestas; base semântica: 609 entidades, 2375 relações; 567 entradas de busca.
- 223 entidades tecnológicas com perfil de implantação; 178 perfis marcados explicitamente como pendentes. Não preencher lacunas com alegações de compatibilidade.
- Capacidades candidatas documentadas para Agno, OpenBot, Paperclip e Python + Ollama. A solução Python não se confunde com o servidor Ollama; Paperclip coordena, não executa o agente.
- Validação automatizada de metadados, duplicidade, tipos de oito predicados, cobertura de perfis e evidências de capacidade; CSV por ficha e relatório JSON como artefatos de CI.
- Orientador integrado: problema, capacidades obrigatórias/desejáveis, restrições de implantação, ordenação, justificativa com relações e fontes, alternativa escolhida, oito etapas propostas e exportação JSON. O orientador anterior permanece como baseline comparativo.
- Testes de contrato JS e Python e smoke test de interface, sem LLM.

## Interpretação
A revisão automática das fichas detecta indicadores no texto, não correção factual. As 178 lacunas de perfil e as demais informações documentais precisam de revisão fonte a fonte, versão, licença e experimentação quando aplicável. O alias não é uma tecnologia. Os contratos de domínio/alcance cobrem oito predicados selecionados; as outras relações exigem curadoria e avaliação semântica por especialistas. Não há validação de todos os vínculos como conhecimento verdadeiro. O orientador não afirma atender requisito não modelado (RAG e canais específicos); registra o que precisa ser verificado. A documentação de uma capacidade não certifica sua execução, e todas as etapas exportadas começam como não executadas.

## Reproduzir
`python auditoria/validar_conhecimento.py` · `node --test pesquisa/test_orientador.cjs` · `python -m unittest discover -s pesquisa -p test_modelo.py -v`.
Consultar os artefatos de CI `auditoria-estatica`: inventário CSV, relatório semântico JSON e auditoria geral. A aprovação do PR é necessária antes do merge. EV06 (runtimes), avaliação científica e revisão factual contínua não são substituídas por esses contratos.
