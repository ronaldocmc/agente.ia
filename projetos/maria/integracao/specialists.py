"""Narrow specialist projections; trusted lab process, not a sandbox."""
from worker import execute
REQUESTS={
    "agenda":{"op":"day","date":"2026-12-05"},
    "tasks":{"op":"day","date":"2026-12-05"},
    "memory":{"op":"memory","query":"MARIA-MEM"},
    "routines":{"op":"day","date":"2026-12-05"},
}
def specialist(db,ledger,task,role):
    if role not in REQUESTS:raise ValueError("Especialista sem operação autorizada")
    receipt=execute(db,ledger,{"task_id":task,"agent":role,"request":REQUESTS[role]})
    data=receipt["result"]
    if role=="agenda":data={"appointments":data["appointments"]}
    elif role=="tasks":data={"tasks":data["tasks"]}
    elif role=="routines":data={"reminders":data["reminders"]}
    else:data={"memories":data}
    return {"role":role,"task_id":task,"replayed":receipt["replayed"],"data":data}
