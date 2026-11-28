"""
Taste-probe session store — best-effort capture of closet paint-test results.

The whole point of the closet sandbox is to LEARN from users, so each finished taste probe
(the choices + the derived read) is logged for analysis. Writes to a Supabase `taste_sessions`
table when KREY_SUPABASE_URL + KREY_SUPABASE_KEY are set; otherwise it's a no-op that reports
`persisted: False`, so the probe still works end-to-end with zero setup (the user still gets
their read; we just don't retain it). Pure stdlib (urllib), same discipline as app/catalog.py —
no new dependency, and a store failure never 500s the probe.

Table (see docs/catalog_schema.sql):
    taste_sessions(session_id text, created_at timestamptz default now(), persona text,
                   confidence float8, n_choices int, choices jsonb, axes jsonb, meta jsonb)
"""
from __future__ import annotations
import json
import os
import time
import urllib.request

_TABLE = "taste_sessions"


def store_configured() -> bool:
    return bool(os.environ.get("KREY_SUPABASE_URL") and os.environ.get("KREY_SUPABASE_KEY"))


def record_session(session_id: str, choices: list, read: dict, meta: dict | None = None) -> dict:
    """Persist one finished probe. Returns {persisted, session_id[, error]}; never raises —
    a logging failure must not break the user's result."""
    if not store_configured():
        return {"persisted": False, "session_id": session_id}
    row = {
        "session_id": session_id,
        "persona": read.get("persona"),
        "confidence": read.get("confidence"),
        "n_choices": read.get("n_choices"),
        "choices": choices,
        "axes": read.get("axes"),
        "meta": meta or {},
    }
    try:
        base = os.environ["KREY_SUPABASE_URL"].rstrip("/")
        key = os.environ["KREY_SUPABASE_KEY"]
        req = urllib.request.Request(f"{base}/rest/v1/{_TABLE}",
                                     data=json.dumps(row).encode(), method="POST")
        req.add_header("apikey", key)
        req.add_header("Authorization", f"Bearer {key}")
        req.add_header("Content-Type", "application/json")
        req.add_header("Prefer", "return=minimal")
        with urllib.request.urlopen(req, timeout=15):
            return {"persisted": True, "session_id": session_id}
    except Exception as e:                       # best-effort: swallow, report, move on
        return {"persisted": False, "session_id": session_id, "error": f"{type(e).__name__}"}


def new_session_id() -> str:
    return "ts_" + format(int(time.time() * 1000), "x") + "_" + os.urandom(3).hex()
