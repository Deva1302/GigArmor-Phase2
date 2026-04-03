"""
Triggers router: /api/triggers
Exposes live trigger states and the simulation endpoint used by TriggersPage.
"""

from fastapi import APIRouter, HTTPException, Depends
from datetime import datetime
from models.triggers import TriggerSimulate
from dependencies import get_current_user
import db.store as store

router = APIRouter()

TRIGGER_THRESHOLDS = {
    "rainfall":  {"threshold": 50,  "unit": "mm/hr", "required_hrs": 2.0},
    "aqi":       {"threshold": 200, "unit": "AQI",   "required_hrs": 3.0},
    "heatwave":  {"threshold": 42,  "unit": "°C",    "required_hrs": 2.0},
    "traffic":   {"threshold": 80,  "unit": "% blocked", "required_hrs": 0},
    "curfew":    {"threshold": 1,   "unit": "order",    "required_hrs": 0},
}


@router.get("")
def list_triggers(_: dict = Depends(get_current_user)):
    """Return all current trigger states."""
    return sorted(store.triggers.values(), key=lambda t: t["id"])


@router.get("/{trigger_id}")
def get_trigger(trigger_id: int, _: dict = Depends(get_current_user)):
    t = store.triggers.get(trigger_id)
    if not t:
        raise HTTPException(status_code=404, detail="Trigger not found")
    return t


@router.post("/simulate")
def simulate_trigger(body: TriggerSimulate, current_user: dict = Depends(get_current_user)):
    """
    Simulate a trigger event (used by ZeroTouchDemo / TriggerCard).
    If value exceeds threshold, changes trigger status to 'firing' and
    auto-creates claims for all active workers in the affected zone.
    """
    cfg = TRIGGER_THRESHOLDS.get(body.trigger_type)
    if not cfg:
        raise HTTPException(status_code=400, detail=f"Unknown trigger_type: {body.trigger_type}")

    # Find the matching trigger record
    trigger = next((t for t in store.triggers.values() if t["type"] == body.trigger_type), None)
    if not trigger:
        raise HTTPException(status_code=404, detail="Trigger record not found")

    fired = body.value >= cfg["threshold"]
    trigger["current_value"] = body.value
    trigger["status"] = "firing" if fired else ("watching" if body.value >= cfg["threshold"] * 0.8 else "normal")
    trigger["last_updated"] = datetime.utcnow().isoformat()

    claims_created = []
    if fired:
        # Auto-create claims for all active workers in affected zone
        zone_id = trigger["zone_id"]
        affected_workers = [
            w for w in store.workers.values()
            if w["status"] == "active" and (zone_id == "all" or w["zone_id"] == zone_id)
        ]
        for worker in affected_workers:
            cid = store.next_id("claims")
            import random
            claim_ref = f"CLM-{9000 + cid}"
            claim = {
                "id": cid,
                "claim_ref": claim_ref,
                "worker_id": worker["id"],
                "trigger_type": body.trigger_type,
                "trigger_detail": f"{body.trigger_type.title()} {body.value}{body.unit}",
                "zone_id": zone_id,
                "zone_name": worker.get("zone_id", zone_id),
                "amount": trigger["payout_amount"],
                "status": "pending",
                "fraud_score": random.randint(5, 20),
                "fraud_flag": None,
                "gps_verified": True,
                "auto_triggered": True,
                "triggered_at": datetime.utcnow().isoformat(),
                "paid_at": None,
                "upi_id": worker.get("upi_id", ""),
            }
            store.claims[cid] = claim
            claims_created.append(claim_ref)

    return {
        "ok": True,
        "fired": fired,
        "trigger_status": trigger["status"],
        "current_value": body.value,
        "threshold": cfg["threshold"],
        "unit": cfg["unit"],
        "claims_created": claims_created,
        "workers_affected": len(claims_created),
    }
