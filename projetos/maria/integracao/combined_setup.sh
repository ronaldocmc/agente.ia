#!/usr/bin/env bash
set -euo pipefail
mkdir -p "$1/receipts" "$RUNNER_TEMP/hermes/plugins" "$RUNNER_TEMP/hermes/tmp"
docker pull "$HERMES_IMAGE"
docker pull "$OLLAMA_IMAGE"
docker pull python:3.12-slim
docker network create --internal maria-internal
docker run -d --name maria-ollama -e OLLAMA_NO_CLOUD=true -e OLLAMA_CONTEXT_LENGTH=65536 "$OLLAMA_IMAGE"
for i in $(seq 1 45); do
  if docker exec maria-ollama ollama list; then break; fi
  sleep 1
done
docker exec maria-ollama ollama pull qwen3.5:4b
docker exec maria-ollama ollama list > "$1/model.txt"
docker network connect maria-internal maria-ollama
docker network disconnect bridge maria-ollama
docker run -d --name maria-bridge --network maria-internal --user "$(id -u):$(id -g)" --read-only --cap-drop ALL --security-opt no-new-privileges -e PYTHONDONTWRITEBYTECODE=1 -v "$GITHUB_WORKSPACE/projetos/maria:/kit:ro" -v "$1:/state:ro" -v "$1/receipts:/receipts" python:3.12-slim python /kit/integracao/hermes_lab_service.py
cp -r projetos/maria/integracao/plugin-maria "$RUNNER_TEMP/hermes/plugins/maria-local"
cat > "$RUNNER_TEMP/hermes/config.yaml" <<'YAML'
model:
  default: "qwen3.5:4b"
  provider: "custom"
  base_url: "http://maria-ollama:11434/v1"
  context_length: 65536
  ollama_num_ctx: 65536
agent:
  max_turns: 6
tools:
  tool_search:
    enabled: "off"
YAML
sudo chown -R 10000:10000 "$RUNNER_TEMP/hermes"
run_hermes() {
  docker run --rm --init --network maria-internal --user 10000:10000 --cap-drop ALL --security-opt no-new-privileges --pids-limit 256 --memory 4g --cpus 2 -e HOME=/opt/data -e TMPDIR=/opt/data/tmp -e HERMES_HOME=/opt/data -e OPENAI_API_KEY=no-key -e MARIA_LAB_MODE=synthetic -e MARIA_DB=indisponivel -e MARIA_BRIDGE_SCRIPT=/client.py -v "$RUNNER_TEMP/hermes:/opt/data" -v "$GITHUB_WORKSPACE/projetos/maria/integracao/hermes_lab_client.py:/client.py:ro" --entrypoint /opt/hermes/.venv/bin/hermes "$HERMES_IMAGE" "$@"
}
run_hermes --version > "$1/hermes-version.txt"
run_hermes plugins enable maria-local
