#!/usr/bin/env bash
set -euo pipefail
run_hermes() {
  docker run --rm --init --network maria-internal --user 10000:10000 --cap-drop ALL --security-opt no-new-privileges --pids-limit 256 --memory 4g --cpus 2 -e HOME=/opt/data -e TMPDIR=/opt/data/tmp -e HERMES_HOME=/opt/data -e OPENAI_API_KEY=no-key -e MARIA_LAB_MODE=synthetic -e MARIA_DB=indisponivel -e MARIA_BRIDGE_SCRIPT=/client.py -v "$RUNNER_TEMP/hermes:/opt/data" -v "$GITHUB_WORKSPACE/projetos/maria/integracao/hermes_lab_client.py:/client.py:ro" --entrypoint /opt/hermes/.venv/bin/hermes "$HERMES_IMAGE" "$@"
}
run_hermes chat --max-turns 6 --toolsets maria -m qwen3.5:4b -q "Use maria_read exatamente uma vez com op=day e date=2026-12-05. Devolva o título da tarefa retornada pela ferramenta, sem inventar."
