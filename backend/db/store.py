"""
In-memory database store.
All data lives in plain Python dicts keyed by ID.
Swap this module for a real DB (SQLAlchemy, MongoDB, etc.) without touching any router.
"""

from typing import Any

# ─── Tables ──────────────────────────────────────────────────────────────────

users:     dict[int, dict] = {}   # user_id -> user record
workers:   dict[int, dict] = {}   # worker_id -> worker record
policies:  dict[int, dict] = {}   # policy_id -> policy record
claims:    dict[int, dict] = {}   # claim_id -> claim record
triggers:  dict[int, dict] = {}   # trigger_id -> trigger record
fraud_flags: dict[int, dict] = {} # flag_id -> fraud flag record

# ─── Auto-increment counters ─────────────────────────────────────────────────

_counters: dict[str, int] = {
    "users": 0,
    "workers": 0,
    "policies": 0,
    "claims": 0,
    "triggers": 0,
    "fraud_flags": 0,
}


def next_id(table: str) -> int:
    _counters[table] += 1
    return _counters[table]


def get_table(table: str) -> dict[int, Any]:
    return {
        "users": users,
        "workers": workers,
        "policies": policies,
        "claims": claims,
        "triggers": triggers,
        "fraud_flags": fraud_flags,
    }[table]
