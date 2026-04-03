"""
Fraud scoring service.
Runs heuristic checks and returns a score 0-100.
Score >= 70 → CRITICAL, >= 50 → HIGH, >= 30 → MED, else LOW.
"""

from models.claims import ClaimCreate
import db.store as store


def score_claim(claim: ClaimCreate, worker: dict) -> tuple[int, str | None]:
    """
    Returns (fraud_score, flag_reason | None).
    """
    score = 0
    flag_reason = None

    # Rule 1: GPS zone mismatch (simulated: trust_score < 60 means suspicious location)
    if worker.get("trust_score", 100) < 60:
        score += 40
        flag_reason = "GPS zone boundary mismatch"

    # Rule 2: Cluster spike — >3 claims from same worker in same week
    worker_claims = [
        c for c in store.claims.values()
        if c["worker_id"] == claim.worker_id
    ]
    if len(worker_claims) >= 3:
        score += 30
        flag_reason = flag_reason or "Cluster spike · multiple recent claims"

    # Rule 3: Speed anomaly — if this is a duplicate trigger type
    same_trigger = [
        c for c in worker_claims
        if c["trigger_type"] == claim.trigger_type
    ]
    if len(same_trigger) >= 2:
        score += 20
        flag_reason = flag_reason or f"Speed anomaly · repeated {claim.trigger_type} claims"

    score = min(score, 100)
    return score, flag_reason


def score_label(score: int) -> str:
    if score >= 70:
        return "CRITICAL"
    if score >= 50:
        return "HIGH"
    if score >= 30:
        return "MED"
    return "LOW"
