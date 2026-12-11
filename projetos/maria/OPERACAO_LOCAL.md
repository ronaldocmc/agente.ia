# Mar.IA — execução local do candidato

Esta versão é um laboratório de operador único e dados sintéticos. Não instalar como serviço exposto na internet nem usar contas pessoais. O fluxo web executa o worker local; os ensaios Paperclip/Hermes são separados e não representam um backend web conectado a esses runtimes.

## Iniciar

Pré-requisito: Python 3.12. Na raiz do repositório:

```sh
python projetos/maria/integracao/launch_lab.py --work maria-lab-novo --port 8765
```

Abra http://127.0.0.1:8765. Escolha Tarefas, crie uma proposta, aprove e consulte. A memória contém uma anotação fictícia sobre pesquisa. O diretório deve ser novo; para reiniciar sem perder os dados:

```sh
python projetos/maria/integracao/web_local.py --synthetic --db maria-lab-novo/core.db --ledger maria-lab-novo/ledger.db --gate maria-lab-novo/gate.db
```

## Registros pessoais

Na interface, use Novo registro pessoal para propor tarefa, compromisso, lembrete ou nota. Compromissos e lembretes exigem data ISO com fuso. Aprove ou recuse na seção Registros propostos; somente aprovação cria o item no banco local. Use Nova consulta para recuperar os registros. Esta operação não agenda entrega nem cria eventos externos.

## Linguagem natural (opcional)

Após homologar MA11, em ambiente virtual instale requirements-agents.txt, inicie Ollama exclusivamente no loopback na porta 11434, com qwen3.5:4b disponível. Adicione --ai ao comando de inicialização. A classificação propõe um papel, não executa ou autoriza. Data e busca de memória são preenchidas explicitamente.

## Verificação

```sh
python -m unittest discover -s projetos/maria -p 'test_*.py' -v
python -m unittest discover -s projetos/maria/integracao -p 'test_*.py' -v
```

Áudio por arquivo WAV: consultar VOICE.md. Interface web não captura microfone nesta versão.

## Bloqueios para produção

- Autenticação real e isolamento por usuário; o controle local não é identidade remota.
- Integração com unesp.IA Vault e credenciais de menor privilégio.
- Google Workspace e WhatsApp: OAuth/consentimento e contas de teste; não estão ativados.
- Integração operacional dos runtimes com a interface, aprovações e auditoria.
- Backup/restauração, monitoramento, TLS e infraestrutura autorizada.
- Validação com áudio humano consentido e tarefas de uso real.
