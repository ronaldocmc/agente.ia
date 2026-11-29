# Voice Gateway experimental
Implementação de referência, não implantada. Python 3.11/3.12. Em terminal, nesta pasta:
```sh
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m unittest test_gateway -v
uvicorn app:app --host 127.0.0.1 --port 8010
```
No Windows, ative com .venv\Scripts\Activate.ps1. O modo demo não inventa STT/TTS. Use STT local ou navegador e TTS do navegador, com agente remoto demo.
Sirva o repositório em http://localhost:8000 (python -m http.server 8000 na raiz) e abra voz-interativa.html. Configure a URL do agente http://127.0.0.1:8010. Para usar GitHub Pages com gateway remoto, configure HTTPS e origem explícita; navegadores podem bloquear acesso de site público a loopback.
## Modo real
Instale requirements-real.txt; obtenha modelo Piper e configuração .json compatíveis e autorizados. Instale Ollama em máquina acessível ao backend e selecione modelo instalado. Configure variáveis no ambiente do processo (o .env.example não é carregado automaticamente):
```sh
export VOICE_MODE=real
export VOICE_TOKEN_FILE=/caminho/protegido/token
export OLLAMA_URL=http://127.0.0.1:11434
export OLLAMA_MODEL=MODELO_INSTALADO
export PIPER_MODEL=/caminho/voz.onnx
uvicorn app:app --host 127.0.0.1 --port 8010
```
Use token de sessão de laboratório no campo da bancada, nunca token administrador de OpenBao nem chave do provedor. Configuração de credenciais em memória, sem armazenamento no navegador. Em produção use identidade institucional, proxy autenticado, TLS, limites de corpo e taxa, quotas, isolamento por cliente, limites de duração decodificada, fila e timeouts de infraestrutura, logs sem conteúdo, e integração OpenBao. Token estático único não é isolamento multiusuário; CORS não é autenticação. Ollama direto é o baseline. PydanticAI é um adaptador opcional com uma ferramenta exclusivamente fictícia de leitura. Não exponha o servidor demo nem real diretamente à internet. Não grave terceiros. Arquivos temporários são removidos ao concluir o processamento; isso não equivale a garantia de apagamento seguro físico.
## Contratos
GET /health; POST /v1/transcriptions multipart file, language; POST /v1/agent JSON text; POST /v1/speech JSON text. Respostas 401, 413, 415, 422, 503 documentadas pelos testes.
## Homologação
Validar arquivos WebM/WAV/OGG reais, português brasileiro, Piper CLI e modelos instalados, CORS, erro de rede e tempo de processamento. O modo real ainda não foi homologado. Sessões full-duplex e OpenBao são etapas separadas.

## Adaptador PydanticAI experimental
Instale `pip install -r requirements-agent.txt` e configure `VOICE_AGENT_PROVIDER=pydanticai`, `VOICE_MODE=real`, token protegido, OLLAMA_URL e OLLAMA_MODEL. O modelo precisa oferecer suporte a tool calling via API compatível OpenAI do Ollama. O adaptador limita requisições e só disponibiliza uma ferramenta de consulta fictícia; não há escrita, memória persistente nem acesso institucional. Compatibilidade e inferência real ainda não homologadas.
## Conversa automática
Na bancada, selecione Navegador, agente didático e síntese de voz, autorize processamento e envio automático. Inicie sessão. Após cada fala reconhecida, o agente responde e a reprodução termina antes da próxima escuta. Limite de 12 turnos; botão de interrupção manual. Não é full-duplex nem barge-in automático. Não use dados reais.
