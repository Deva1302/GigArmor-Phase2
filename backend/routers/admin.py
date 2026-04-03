"""
Admin router: /api/admin
Powers the AdminPage — metrics panel, zone heatmap, fraud review table.
"""

from fastapi import APIRouter, HTTPException, Depends
from datetime import datetime
from dependencies import require_admin
import db.store as store

router = APIRouter()

ZONES_META = {
    "z1":  {"name": "Zone 1 – Indiranagar",    "risk_score": 22, "color": "green"},
    "z2":  {"name": "Zone 2 – Bellandur",      "risk_score": 72, "color": "red"},
    "z4":  {"name": "Zone 4 – Koramangala",    "risk_score": 78, "color": "red"},
    "z7":  {"name": "Zone 7 – Whitefield",     "risk_score": 54, "color": "amber"},
    "z9":  {"name": "Zone 9 – Electronic City","risk_score": 48, "color": "amber"},
    "z12": {"name": "Zone 12 – HSR Layout",    "risk_score": 22, "color": "green"},
}


@router.get("/metrics")
def get_metrics(_: dict = Depends(require_admin)):
    """Return the 5-panel metrics for the AdminPage MetricsPanel component."""
    active_workers = sum(1 for w in store.workers.values() if w.get("status") == "active")
    weekly_premiums = sum(p["weekly_premium"] for p in store.policies.values() if p["status"] == "active")
    payouts_this_week = sum(
        c["amount"] for c in store.claims.values()
        if c["status"] == "paid"
    )
    total_policies = len([p for p in store.policies.values() if p["status"] == "active"])

    return {
        "active_partners": active_workers,
        "weekly_premiums_inr": weekly_premiums,
        "payouts_this_week_inr": payouts_this_week,
        "fund_reserve_inr": 840000,   # static for demo (real: premiums - payouts + float)
        "ml_accuracy_pct": 94.2,
        "total_active_policies": total_policies,
        "week_label": f"Week {datetime.utcnow().isocalendar()[1]}, FY2025-26",
    }


@router.get("/zones/heatmap")
def zone_heatmap(_: dict = Depends(require_admin)):
    """Return per-zone risk data for the Heatmap component."""
    rows = []
    for zone_id, meta in sorted(ZONES_META.items(), key=lambda x: -x[1]["risk_score"]):
        worker_count = sum(1 for w in store.workers.values() if w.get("zone_id") == zone_id)
        active_claims = sum(1 for c in store.claims.values() if c.get("zone_id") == zone_id and c["status"] == "pending")
        rows.append({
            "zone_id": zone_id,
            "zone_name": meta["name"],
            "risk_score": meta["risk_score"],
            "risk_pct": f"{meta['risk_score']}%",
            "color": meta["color"],
            "worker_count": worker_count,
            "active_claims": active_claims,
        })
    return rows


@router.get("/fraud-flags")
def get_fraud_flags(_: dict = Depends(require_admin)):
    """Return all flagged claims for the FraudTable component."""
    return sorted(store.fraud_flags.values(), key=lambda x: -x.get("fraud_score", 0))


@router.patch("/fraud-flags/{flag_id}")
def update_fraud_flag(flag_id: int, status: str, _: dict = Depends(require_admin)):
    """Admin: mark a fraud flag as reviewed, cleared, or escalated."""
    flag = store.fraud_flags.get(flag_id)
    if not flag:
        raise HTTPException(status_code=404, detail="Flag not found")
    allowed = {"review", "cleared", "escalated", "pending"}
    if status not in allowed:
        raise HTTPException(status_code=400, detail=f"status must be one of {allowed}")
    flag["status"] = status
    flag["reviewed_at"] = datetime.utcnow().isoformat()
    return flag


@router.get("/summary")
def admin_summary(_: dict = Depends(require_admin)):
    """Single call that returns everything the AdminPage needs."""
    metrics   = get_metrics(_)
    heatmap   = zone_heatmap(_)
    fraud     = get_fraud_flags(_)
    return {
        "metrics": metrics,
        "zone_heatmap": heatmap,
        "fraud_flags": fraud,
    }
