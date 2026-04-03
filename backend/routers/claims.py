"""
Claims router: /api/claims
Handles claim listing, zero-touch demo, and admin status updates.
"""

from fastapi import APIRouter, HTTPException, Depends
from datetime import datetime
from models.claims import ClaimCreate, ClaimStatusUpdate
from services.fraud_service import score_claim, score_label
from dependencies import get_current_user, require_admin
import db.store as store

router = APIRouter()


def _my_worker(user_id: int):
    return next((w for w in store.workers.values() if w.get("user_id") == user_id), None)


@router.get("/mine")
def my_claims(current_user: dict = Depends(get_current_user)):
    """Return all claims for the logged-in worker."""
    worker = _my_worker(current_user["id"])
    if not worker:
        return []
    claims = [c for c in store.claims.values() if c["worker_id"] == worker["id"]]
    return sorted(claims, key=lambda x: x.get("triggered_at", ""), reverse=True)


@router.get("/{claim_id}")
def get_claim(claim_id: int, current_user: dict = Depends(get_current_user)):
    claim = store.claims.get(claim_id)
    if not claim:
        raise HTTPException(status_code=404, detail="Claim not found")

    # Workers can only see their own claims
    if current_user["role"] != "admin":
        worker = _my_worker(current_user["id"])
        if not worker or claim["worker_id"] != worker["id"]:
            raise HTTPException(status_code=403, detail="Not authorised")

    return claim


@router.post("")
def create_claim(body: ClaimCreate, current_user: dict = Depends(get_current_user)):
    """Manually create a claim (used for testing; production claims are auto-triggered)."""
    worker = store.workers.get(body.worker_id)
    if not worker:
        raise HTTPException(status_code=404, detail="Worker not found")

    fraud_score, fraud_flag = score_claim(body, worker)
    status = "flagged" if fraud_score >= 50 else "pending"

    cid = store.next_id("claims")
    claim = {
        "id": cid,
        "claim_ref": f"CLM-{9000 + cid}",
        "fraud_score": fraud_score,
        "fraud_flag": fraud_flag,
        "status": status,
        "triggered_at": datetime.utcnow().isoformat(),
        "paid_at": None,
        **body.model_dump(),
    }
    store.claims[cid] = claim

    # If flagged, add to fraud table
    if fraud_flag:
        fid = store.next_id("fraud_flags")
        store.fraud_flags[fid] = {
            "id": fid,
            "rider_id": worker.get("rider_id", f"GA-{body.worker_id}"),
            "zone_id": body.zone_id,
            "amount": body.amount,
            "flag_reason": fraud_flag,
            "fraud_score": fraud_score,
            "score_label": score_label(fraud_score),
            "status": "review",
            "claim_ref": claim["claim_ref"],
            "created_at": datetime.utcnow().isoformat(),
        }

    return claim


@router.post("/zero-touch-demo")
def zero_touch_demo(_: dict = Depends(get_current_user)):
    """
    Simulate the 5-step zero-touch pipeline shown on the ClaimsPage.
    Returns ordered pipeline steps with timestamps for the frontend to animate.
    """
    now = datetime.utcnow()
    steps = [
        {"step": 1, "label": "Trigger Detected",   "detail": "OpenWeatherMap: 82mm/hr in Zone 4", "ok": True, "ts": now.isoformat()},
        {"step": 2, "label": "GPS Verified",        "detail": "Worker located in Zone 4 — confirmed", "ok": True, "ts": now.isoformat()},
        {"step": 3, "label": "Fraud Check",         "detail": "Score: 12 — LOW risk. Auto-approved", "ok": True, "ts": now.isoformat()},
        {"step": 4, "label": "Payout Queued",       "detail": "₹210 queued to rajan@upi", "ok": True, "ts": now.isoformat()},
        {"step": 5, "label": "UPI Transfer Sent",   "detail": "₹210 paid · IMPS ref #GA88210427", "ok": True, "ts": now.isoformat()},
    ]
    return {"ok": True, "steps": steps, "payout_amount": 210, "upi_id": "rajan@upi"}


@router.patch("/{claim_id}/status")
def update_claim_status(claim_id: int, body: ClaimStatusUpdate, _: dict = Depends(require_admin)):
    """Admin: approve, pay, flag, or reject a claim."""
    claim = store.claims.get(claim_id)
    if not claim:
        raise HTTPException(status_code=404, detail="Claim not found")

    allowed = {"pending", "paid", "flagged", "rejected"}
    if body.status not in allowed:
        raise HTTPException(status_code=400, detail=f"status must be one of {allowed}")

    claim["status"] = body.status
    if body.status == "paid":
        claim["paid_at"] = body.paid_at or datetime.utcnow().isoformat()
        # Update policy totals
        policy = next((p for p in store.policies.values() if p["worker_id"] == claim["worker_id"]), None)
        if policy:
            policy["total_paid_out"] = policy.get("total_paid_out", 0) + claim["amount"]

    return claim


@router.get("")
def list_all_claims(_: dict = Depends(require_admin)):
    return sorted(store.claims.values(), key=lambda x: x.get("triggered_at", ""), reverse=True)
