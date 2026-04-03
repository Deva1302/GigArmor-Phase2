"""
Workers router: /api/workers
Handles the 5-step registration flow and worker management.
"""

from fastapi import APIRouter, HTTPException, Depends
from datetime import datetime
from models.workers import WorkerCreate, WorkerUpdate
from dependencies import get_current_user, require_admin
import db.store as store

router = APIRouter()

ZONES = {
    "z1":  {"id": "z1",  "name": "Zone 1 – Indiranagar",    "premium": 42, "risk": "LOW",  "score": 22},
    "z2":  {"id": "z2",  "name": "Zone 2 – Bellandur",      "premium": 76, "risk": "HIGH", "score": 72},
    "z4":  {"id": "z4",  "name": "Zone 4 – Koramangala",    "premium": 84, "risk": "HIGH", "score": 78},
    "z7":  {"id": "z7",  "name": "Zone 7 – Whitefield",     "premium": 58, "risk": "MED",  "score": 54},
    "z9":  {"id": "z9",  "name": "Zone 9 – Electronic City","premium": 62, "risk": "MED",  "score": 48},
    "z12": {"id": "z12", "name": "Zone 12 – HSR Layout",     "premium": 45, "risk": "LOW",  "score": 22},
}


@router.get("/zones")
def list_zones():
    """Return all coverage zones with risk and premium data."""
    return list(ZONES.values())


@router.post("/register")
def register_worker(body: WorkerCreate, current_user: dict = Depends(get_current_user)):
    """
    Complete the 5-step onboarding flow (Steps 1-4 data consolidated here).
    One user can have one active worker profile.
    """
    if body.zone_id not in ZONES:
        raise HTTPException(status_code=400, detail=f"Unknown zone_id: {body.zone_id}")

    # Prevent duplicate registration for same user
    existing = next((w for w in store.workers.values() if w.get("user_id") == current_user["id"]), None)
    if existing:
        raise HTTPException(status_code=409, detail="Worker profile already exists for this account")

    wid = store.next_id("workers")
    zone = ZONES[body.zone_id]
    worker = {
        "id": wid,
        "user_id": current_user["id"],
        "trust_score": 75,
        "status": "active",
        "registered_at": datetime.utcnow().isoformat(),
        **body.model_dump(),
    }
    store.workers[wid] = worker

    # Auto-create a policy upon registration
    pid = store.next_id("policies")
    store.policies[pid] = {
        "id": pid,
        "worker_id": wid,
        "zone_id": body.zone_id,
        "zone_name": zone["name"],
        "weekly_premium": zone["premium"],
        "max_weekly_payout": zone["premium"] * 10,
        "risk_level": zone["risk"],
        "coverage_triggers": ["rainfall>50mm/hr", "AQI>200", "temp>42C", "traffic_shutdown", "curfew"],
        "status": "active",
        "activated_at": datetime.utcnow().isoformat(),
        "total_paid_in": 0,
        "total_paid_out": 0,
    }

    return {"worker": worker, "policy_id": pid, "ok": True}


@router.get("/me")
def my_worker_profile(current_user: dict = Depends(get_current_user)):
    """Get the current user's worker profile."""
    worker = next((w for w in store.workers.values() if w.get("user_id") == current_user["id"]), None)
    if not worker:
        raise HTTPException(status_code=404, detail="No worker profile found. Please complete registration.")
    return worker


@router.patch("/me")
def update_my_worker(body: WorkerUpdate, current_user: dict = Depends(get_current_user)):
    worker = next((w for w in store.workers.values() if w.get("user_id") == current_user["id"]), None)
    if not worker:
        raise HTTPException(status_code=404, detail="Worker profile not found")

    updates = body.model_dump(exclude_none=True)
    if "zone_id" in updates and updates["zone_id"] not in ZONES:
        raise HTTPException(status_code=400, detail="Unknown zone_id")

    worker.update(updates)
    return worker


@router.get("")
def list_workers(_: dict = Depends(require_admin)):
    """Admin: list all workers."""
    return list(store.workers.values())


@router.get("/{worker_id}")
def get_worker(worker_id: int, _: dict = Depends(require_admin)):
    worker = store.workers.get(worker_id)
    if not worker:
        raise HTTPException(status_code=404, detail="Worker not found")
    return worker
