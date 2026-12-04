# Mar.IA Voz — MA06.1

Adaptadores locais Faster-Whisper (STT português) e Piper (TTS). Escolha de modelo e dispositivo pelo operador via CLI. Nenhum download automático planejado; use modelos locais completos e confiáveis, verifique licenças. Não há envio remoto de áudio. Entradas PCM WAV limitadas a 16 MiB e 120 s. Transcrição é dado não confiável, sempre apresentada para revisão, nunca despachada automaticamente. Síntese salva arquivo novo, sem sobrescrever. Não usar dados pessoais nesta etapa.

```sh
python -m pip install -r projetos/maria/requirements-voice.txt
python projetos/maria/voice_cli.py transcrever --model /modelos/whisper --audio exemplo.wav
python projetos/maria/voice_cli.py falar --model /modelos/voz-pt.onnx --text "Bom dia" --out resposta.wav
python -m unittest discover -s projetos/maria -p 'test_*.py' -v
```

Testes unitários usam PCM sintético e STT substituto, não provam inferência real. Pendentes: fixar versões e hashes de modelos, avaliar STT/TTS reais em pt-BR, interface Web de microfone, autorização e integração Hermes/Paperclip, mensagens WhatsApp, streaming conversacional, retenção e segurança de produção. Não publicar áudio pessoal em CI.
