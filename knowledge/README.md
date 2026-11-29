# Base de conhecimento — etapa inicial

`navigation.json` registra grupos e correções editoriais. `python3 scripts/build_knowledge.py` inventaria páginas HTML, gera `assets/knowledge-index.json` e `knowledge/audit.json`. O modo `--strict` também reprova links relativos ausentes. A auditoria não valida âncoras, links externos nem equivalência semântica. Nesta fase, o grafo e a base semântica existentes permanecem intactos. A fonte editorial dos relacionamentos será migrada em etapa posterior. Não confundir presença de página com validação experimental.
