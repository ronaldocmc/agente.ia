# Base de conhecimento do Agente.IA

O registro editorial `registry.json` concentra as relações curadas do grafo e os metadados de pesquisa. `navigation.json` contém os grupos de navegação. Execute:

    python scripts/sync_knowledge.py
    python scripts/package_paperclip.py
    python scripts/build_knowledge.py
    python laboratorios/paperclip-13/simular.py --all

O catálogo e a Wiki exibem índices derivados do grafo, preservando os textos editoriais. A busca possui fallback estático e pode complementar o índice com o inventário HTML publicado. O modo --check verifica divergência entre registro e arquivos gerados. A auditoria verifica links relativos, âncoras, IDs do grafo, relações e cobertura. O modo --strict também reprova links ausentes e lacunas de cobertura. O workflow produz o ZIP e o inventário como artefatos; publicação no Pages exige que os arquivos gerados sejam incluídos na implantação. A base semântica histórica e as relações científicas ainda requerem migração e curadoria. A presença de uma entidade não comprova validação experimental.
