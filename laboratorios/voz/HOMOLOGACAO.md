# Encerramento da implementação didática de voz
Aprovado para revisão de código, não homologado operacionalmente. A versão inclui 12 roteiros, bancada com três modos STT, síntese, agente didático, conversa por turnos, gateway FastAPI, adaptador PydanticAI e experimento local de interrupção por energia.

| Teste | Critério | Evidência requerida |
|---|---|---|
| Navegador | Gravar, transcrever, escutar e liberar microfone | Edge/Chrome, versão e resultado |
| Whisper WASM | Transcrição real de WAV e gravação em pt-BR | Modelo, WER e latência |
| Gateway | STT/agent/TTS com autenticação e falhas | Logs redigidos e códigos HTTP |
| Ollama/PydanticAI | Consulta fictícia e ferramenta read-only | Modelo e chamadas observadas |
| Turnos | Encerrar, cancelar, reiniciar e retirar autorização | Nenhum microfone ativo após saída |
| Interrupção | Detectar energia acima do limiar e cancelar áudio | Repetições com fones, ruído e silêncio |
| Segurança | Origem, token, limites, TLS, retenção | Testes negativos e revisão |

Ainda pendentes: validação de modelos reais, testes acústicos, publicação Pages e execução CI. LiveKit/Pipecat são roteiros, não adaptadores implantados. Full-duplex, VAD treinado, OpenBao e canais WhatsApp/Telegram reais são integrações futuras, não requisitos comprovados pela bancada. Não implantar em produção sem revisão de identidade, isolamento, quotas e segurança.
