#!/usr/bin/env bash
set -euo pipefail
HERMES_IMAGE=nousresearch/hermes-agent@sha256:bc79a80fc9cb97521f4380c5d5b2ad88e2469e50fc1d5027339bbb42cc206854
OLLAMA_IMAGE=ollama/ollama@sha256:7e8c7ba387b11b09dcce1eff1118b1ab433564ed263434a7730c209f2ee346f4
HERE=$(cd "$(dirname "$0")" && pwd)
STATE="$(dirname "$1")/../hermes-runtime"
run_hermes() {
  docker run --rm --init --network maria-internal --user 10000:10000 --cap-drop ALL --security-opt no-new-privileges --pids-limit 256 --memory 4g --cpus 2 -e HOME=/opt/data -e TMPDIR=/opt/data/tmp -e HERMES_HOME=/opt/data -e OPENAI_API_KEY=no-key -e MARIA_LAB_MODE=synthetic -e MARIA_DB=indisponivel -e MARIA_BRIDGE_SCRIPT=/client.py -v "$STATE:/opt/data" -v "$HERE/hermes_lab_client.py:/client.py:ro" --entrypoint /opt/hermes/.venv/bin/hermes "$HERMES_IMAGE" "$@"
}
run_hermes chat --max-turns 6 --toolsets maria -m qwen3.5:4b -q "Use maria_read exatamente uma vez com op=day e date=2026-12-05. Devolva o título da tarefa retornada pela ferramenta, sem inventar."
