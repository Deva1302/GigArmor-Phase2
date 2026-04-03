"""
Policies router: /api/policies
"""

from fastapi import APIRouter, HTTPException, Depends
from datetime import datetime, timedelta
from models.policies import PolicyCreate, PolicyUpdate
from dependencies import get_current_user, require_admin
import db.store as store

router = APIRouter()

ZONES = {
    "z1":  {"premium": 42, "risk": "LOW",  "name": "Zone 1 – Indiranagar"},
    "z2":  {"premium": 76, "risk": "HIGH", "name": "Zone 2 – Bellandur"},
    "z4":  {"premium": 84, "risk": "HIGH", "name": "Zone 4 – Koramangala"},
    "z7":  {"premium": 58, "risk": "MED",  "name": "Zone 7 – Whitefield"},
    "z9":  {"premium": 62, "risk": "MED",  "name": "Zone 9 – Electronic City"},
    "z12": {"premium": 45, "risk": "LOW",  "name": "Zone 12 – HSR Layout"},
}


def _my_worker(user_id: int):
    return next((w for w in store.workers.values() if w.get("user_id") == user_id), None)


@router.get("/mine")
def my_policy(current_user: dict = Depends(get_current_user)):
    """Return the active policy for the logged-in worker."""
    worker = _my_worker(current_user["id"])
    if not worker:
        raise HTTPException(status_code=404, detail="No worker profile found")

    policy = next((p for p in store.policies.values() if p["worker_id"] == worker["id"]), None)
    if not policy:
        raise HTTPException(status_code=404, detail="No policy found. Please complete registration.")

    # Attach zone meta
    zone = ZONES.get(policy["zone_id"], {})
    return {**policy, "zone_meta": zone}


@router.get("/mine/payouts")
def my_payouts(current_user: dict = Depends(get_current_user)):
    """Return payout history (paid claims) for the current worker."""
    worker = _my_worker(current_user["id"])
    if not worker:
        raise HTTPException(status_code=404, detail="No worker profile found")

    paid = [
        c for c in store.claims.values()
        if c["worker_id"] == worker["id"] and c["status"] in ("paid", "pending", "flagged")
    ]
    return sorted(paid, key=lambda x: x.get("triggered_at", ""), reverse=True)


@router.post("")
def create_policy(body: PolicyCreate, current_user: dict = Depends(get_current_user)):
    if body.zone_id not in ZONES:
        raise HTTPException(status_code=400, detail="Unknown zone_id")

    zone = ZONES[body.zone_id]
    pid = store.next_id("policies")
    policy = {
        "id": pid,
        "worker_id": body.worker_id,
        "zone_id": body.zone_id,
        "zone_name": zone["name"],
        "weekly_premium": zone["premium"],
        "max_weekly_payout": zone["premium"] * 10,
        "risk_level": zone["risk"],
        "coverage_triggers": ["rainfall>50mm/hr", "AQI>200", "temp>42C", "traffic_shutdown", "curfew"],
        "status": "active",
        "activated_at": datetime.utcnow().isoformat(),
        "next_renewal": (datetime.utcnow() + timedelta(days=7)).isoformat(),
        "total_paid_in": 0,
        "total_paid_out": 0,
    }
    store.policies[pid] = policy
    return policy


@router.patch("/{policy_id}")
def update_policy(policy_id: int, body: PolicyUpdate, current_user: dict = Depends(get_current_user)):
    policy = store.policies.get(policy_id)
    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found")

    # Verify ownership unless admin
    if current_user["role"] != "admin":
        worker = _my_worker(current_user["id"])
        if not worker or policy["worker_id"] != worker["id"]:
            raise HTTPException(status_code=403, detail="Not your policy")

    updates = body.model_dump(exclude_none=True)
    if "zone_id" in updates:
        zone = ZONES.get(updates["zone_id"])
        if not zone:
            raise HTTPException(status_code=400, detail="Unknown zone_id")
        updates["zone_name"] = zone["name"]
        updates["weekly_premium"] = zone["premium"]
        updates["max_weekly_payout"] = zone["premium"] * 10
        updates["risk_level"] = zone["risk"]

    policy.update(updates)
    return policy


@router.get("")
def list_policies(_: dict = Depends(require_admin)):
    return list(store.policies.values())
