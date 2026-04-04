"""
Seed the in-memory store with realistic GigArmor demo data.
Called once on application startup.
"""

from datetime import datetime, timedelta
from services.auth_service import hash_password
import db.store as store

ZONES = {
    "z1":  {"id": "z1",  "name": "Zone 1 – Indiranagar",   "premium": 42, "risk": "LOW",  "score": 22},
    "z2":  {"id": "z2",  "name": "Zone 2 – Bellandur",     "premium": 76, "risk": "HIGH", "score": 72},
    "z4":  {"id": "z4",  "name": "Zone 4 – Koramangala",   "premium": 84, "risk": "HIGH", "score": 78},
    "z7":  {"id": "z7",  "name": "Zone 7 – Whitefield",    "premium": 58, "risk": "MED",  "score": 54},
    "z9":  {"id": "z9",  "name": "Zone 9 – Electronic City","premium": 62, "risk": "MED",  "score": 48},
    "z12": {"id": "z12", "name": "Zone 12 – HSR Layout",    "premium": 45, "risk": "LOW",  "score": 22},
}


def seed_database():
    if store.users.values():
        print("[GigArmor] Database already populated. Skipping seed.")
        return
        
    _seed_users()
    _seed_workers()
    _seed_policies()
    _seed_triggers()
    _seed_claims()
    _seed_fraud_flags()
    print("[GigArmor] Database seeded successfully.")


def _seed_users():
    admin_id = store.next_id("users")
    store.users[admin_id] = {
        "id": admin_id,
        "name": "Admin User",
        "email": "admin@gigarmor.com",
        "password_hash": hash_password("admin123"),
        "role": "admin",
        "created_at": datetime.utcnow().isoformat(),
    }

    user_id = store.next_id("users")
    store.users[user_id] = {
        "id": user_id,
        "name": "Rajan Singh",
        "email": "user@gigarmor.com",
        "password_hash": hash_password("user123"),
        "role": "user",
        "created_at": datetime.utcnow().isoformat(),
    }


def _seed_workers():
    w1 = store.next_id("workers")
    store.workers[w1] = {
        "id": w1,
        "user_id": 2,  # Rajan Singh
        "full_name": "Rajan Singh",
        "mobile": "+91 98765 43210",
        "platform": "Zomato",
        "rider_id": "ZMTO-BLR-28841",
        "city": "Bengaluru",
        "experience": "3–5 years",
        "upi_id": "rajan@upi",
        "aadhaar_last4": "5432",
        "zone_id": "z4",
        "trust_score": 87,
        "status": "active",
        "registered_at": (datetime.utcnow() - timedelta(days=30)).isoformat(),
    }

    # Extra workers for admin metrics
    for i, (name, zone, platform) in enumerate([
        ("Priya Sharma", "z1", "Swiggy"),
        ("Mohammed Irfan", "z7", "Both"),
        ("Suresh Kumar", "z2", "Swiggy"),
        ("Ananya Das", "z9", "Zomato"),
    ], start=2):
        wid = store.next_id("workers")
        store.workers[wid] = {
            "id": wid,
            "user_id": None,
            "full_name": name,
            "mobile": f"+91 9000{i:06d}",
            "platform": platform,
            "rider_id": f"GA-BLR-{1000+i}",
            "city": "Bengaluru",
            "experience": "1–3 years",
            "upi_id": f"{name.split()[0].lower()}@upi",
            "aadhaar_last4": f"{1000+i}",
            "zone_id": zone,
            "trust_score": 60 + i * 5,
            "status": "active",
            "registered_at": (datetime.utcnow() - timedelta(days=20 - i)).isoformat(),
        }


def _seed_policies():
    p1 = store.next_id("policies")
    store.policies[p1] = {
        "id": p1,
        "worker_id": 1,
        "zone_id": "z4",
        "zone_name": ZONES["z4"]["name"],
        "weekly_premium": 84,
        "max_weekly_payout": 840,
        "risk_level": "HIGH",
        "coverage_triggers": ["rainfall>50mm/hr", "AQI>200", "temp>42C", "traffic_shutdown", "curfew"],
        "status": "active",
        "activated_at": (datetime.utcnow() - timedelta(days=28)).isoformat(),
        "next_renewal": (datetime.utcnow() + timedelta(days=2)).isoformat(),
        "total_paid_in": 84 * 4,
        "total_paid_out": 180 + 230,
    }


def _seed_triggers():
    trigger_seeds = [
        {
            "name": "Rainfall Trigger",
            "type": "rainfall",
            "icon": "🌧️",
            "api_source": "OpenWeatherMap · IMD",
            "status": "firing",
            "current_value": 82,
            "threshold": 50,
            "unit": "mm/hr",
            "duration_hrs": 2.4,
            "zone_id": "z4",
            "payout_amount": 210,
            "workers_affected": 342,
        },
        {
            "name": "AQI / Pollution Trigger",
            "type": "aqi",
            "icon": "🌫️",
            "api_source": "CPCB AQI · IQAir",
            "status": "watching",
            "current_value": 218,
            "threshold": 200,
            "unit": "AQI",
            "duration_hrs": 1.2,
            "zone_id": "z4",
            "payout_amount": 230,
            "workers_affected": 0,
        },
        {
            "name": "Heatwave Trigger",
            "type": "heatwave",
            "icon": "🌡️",
            "api_source": "IMD Weather · AccuWeather",
            "status": "normal",
            "current_value": 36,
            "threshold": 42,
            "unit": "°C",
            "duration_hrs": 0,
            "zone_id": "all",
            "payout_amount": 180,
            "workers_affected": 0,
        },
        {
            "name": "Traffic Shutdown Trigger",
            "type": "traffic",
            "icon": "🚦",
            "api_source": "Google Maps · BBMP Alerts",
            "status": "watching",
            "current_value": 62,
            "threshold": 80,
            "unit": "% blocked",
            "duration_hrs": 4,
            "zone_id": "z2",
            "payout_amount": 90,
            "workers_affected": 0,
        },
        {
            "name": "Curfew / Sec 144 Trigger",
            "type": "curfew",
            "icon": "🚨",
            "api_source": "Govt. Alert Feed · PIB RSS",
            "status": "normal",
            "current_value": 0,
            "threshold": 1,
            "unit": "order issued",
            "duration_hrs": 0,
            "zone_id": "all",
            "payout_amount": 280,
            "workers_affected": 0,
        },
    ]
    for t in trigger_seeds:
        tid = store.next_id("triggers")
        store.triggers[tid] = {
            "id": tid,
            "last_updated": datetime.utcnow().isoformat(),
            **t,
        }


def _seed_claims():
    claims_data = [
        {
            "claim_ref": "CLM-8821",
            "worker_id": 1,
            "trigger_type": "rainfall",
            "trigger_detail": "Heavy Rainfall 82mm",
            "zone_id": "z4",
            "zone_name": ZONES["z4"]["name"],
            "amount": 210,
            "status": "pending",
            "fraud_score": 12,
            "fraud_flag": None,
            "gps_verified": True,
            "auto_triggered": True,
            "triggered_at": (datetime.utcnow() - timedelta(days=2, hours=9, minutes=28)).isoformat(),
            "paid_at": None,
            "upi_id": "rajan@upi",
        },
        {
            "claim_ref": "CLM-8714",
            "worker_id": 1,
            "trigger_type": "heatwave",
            "trigger_detail": "Heatwave 42°C",
            "zone_id": "z4",
            "zone_name": ZONES["z4"]["name"],
            "amount": 180,
            "status": "paid",
            "fraud_score": 8,
            "fraud_flag": None,
            "gps_verified": True,
            "auto_triggered": True,
            "triggered_at": (datetime.utcnow() - timedelta(days=10)).isoformat(),
            "paid_at": (datetime.utcnow() - timedelta(days=10, minutes=-3)).isoformat(),
            "upi_id": "rajan@upi",
        },
        {
            "claim_ref": "CLM-8603",
            "worker_id": 1,
            "trigger_type": "aqi",
            "trigger_detail": "AQI Spike 258",
            "zone_id": "z4",
            "zone_name": ZONES["z4"]["name"],
            "amount": 230,
            "status": "flagged",
            "fraud_score": 64,
            "fraud_flag": "GPS zone boundary mismatch",
            "gps_verified": False,
            "auto_triggered": True,
            "triggered_at": (datetime.utcnow() - timedelta(days=17)).isoformat(),
            "paid_at": None,
            "upi_id": "rajan@upi",
        },
    ]
    for c in claims_data:
        cid = store.next_id("claims")
        store.claims[cid] = {"id": cid, **c}


def _seed_fraud_flags():
    flags = [
        {
            "rider_id": "GIG-2024-01122",
            "zone_id": "z4",
            "amount": 210,
            "flag_reason": "GPS mismatch · Zone boundary",
            "fraud_score": 64,
            "score_label": "HIGH",
            "status": "review",
            "claim_ref": "CLM-8603",
        },
        {
            "rider_id": "GIG-2024-03341",
            "zone_id": "z2",
            "amount": 180,
            "flag_reason": "Cluster spike · 12 claims/4min",
            "fraud_score": 81,
            "score_label": "CRITICAL",
            "status": "review",
            "claim_ref": "CLM-8512",
        },
        {
            "rider_id": "GIG-2024-07812",
            "zone_id": "z7",
            "amount": 240,
            "flag_reason": "Speed anomaly · 3rd occurrence",
            "fraud_score": 52,
            "score_label": "MED",
            "status": "pending",
            "claim_ref": "CLM-8477",
        },
    ]
    for f in flags:
        fid = store.next_id("fraud_flags")
        store.fraud_flags[fid] = {"id": fid, "created_at": datetime.utcnow().isoformat(), **f}
