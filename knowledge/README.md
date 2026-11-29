# Base de conhecimento do Agente.IA

O registro editorial `registry.json` concentra as relações curadas do grafo e os metadados de pesquisa. `navigation.json` contém os grupos de navegação. Execute:

    python scripts/sync_knowledge.py
    python scripts/package_paperclip.py
    python scripts/build_knowledge.py
    python laboratorios/paperclip-13/simular.py --all

O catálogo e a Wiki exibem índices derivados do grafo, preservando os textos editoriais. A busca possui fallback estático e pode complementar o índice com o inventário HTML publicado. O modo --check verifica divergência entre registro e arquivos gerados. A auditoria verifica links relativos, âncoras, IDs do grafo, relações e cobertura. O modo --strict também reprova links ausentes e lacunas de cobertura. O workflow produz o ZIP e o inventário como artefatos; publicação no Pages exige que os arquivos gerados sejam incluídos na implantação. A base semântica histórica e as relações científicas ainda requerem migração e curadoria. A presença de uma entidade não comprova validação experimental.

A base semântica agora recebe o complemento do registro central por `python scripts/merge_semantics.py`; use `--check` para verificar cobertura. As 42 fichas de seleção por capacidades e as evidências históricas foram preservadas. A sincronização é aditiva, não remove automaticamente registros históricos. O ZIP isolado é um artefato do Actions; o índice dos laboratórios oferece também o ZIP do repositório inteiro.

A navegação compartilhada também é gerada de navigation.json; o teste --check detecta divergências. Os títulos são definidos no campo labels. A busca resolve endereços a partir do próprio script, inclusive em páginas aninhadas.
