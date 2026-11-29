"""Destino sintético versionado e trilha de auditoria de aplicação."""
import hmac
import json
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

VALUES = {"1": "agenteia-lab-sintetico", "2": "agenteia-lab-sintetico-v2"}
STATUSES = {"AUTHORIZED", "DENIED", "UNAVAILABLE"}

def destination(version_file=None):
    def accepts(value):
        version = Path(version_file).read_text(encoding="utf-8").strip() if version_file else "1"
        if version not in VALUES:
            raise ValueError("Versão do destino inválida")
        return hmac.compare_digest(value.encode(), VALUES[version].encode())
    return accepts

def audit(status, started, clock, stream=None):
    if status not in STATUSES:
        status = "UNAVAILABLE"
    event = {"event_id": str(uuid.uuid4()), "timestamp": datetime.now(timezone.utc).isoformat(),
             "operation": "consulta", "result": status,
             "duration_ms": round(max(0, clock() - started) * 1000, 2)}
    print(json.dumps(event, separators=(",", ":")), file=stream or sys.stderr, flush=True)
