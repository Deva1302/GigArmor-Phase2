"""
Premium router: /api/premium
Exposes the server-side ML premium calculation engine.
"""

from fastapi import APIRouter, Depends
from models.premium import PremiumInput, PremiumResult
from services.premium_service import calculate_premium
from dependencies import get_current_user

router = APIRouter()


@router.post("/calculate", response_model=PremiumResult)
def calculate(body: PremiumInput, _: dict = Depends(get_current_user)):
    """
    Calculate parametric premium given environmental and worker factors.
    Mirrors the frontend usePremium.js logic exactly.
    """
    return calculate_premium(body)


@router.get("/factors")
def get_factors(_: dict = Depends(get_current_user)):
    """Return the factor definitions used in premium calculation (for FactorAdjustments.jsx)."""
    return {
        "base_premium": 58,
        "factors": [
            {"key": "rain",    "label": "Rainfall",       "unit": "mm/hr", "threshold": 50,  "adj_per_unit": "+₹3 per 10mm above 50"},
            {"key": "aqi",     "label": "AQI",            "unit": "AQI",   "threshold": 150, "adj_per_unit": "+₹3 per 50 AQI above 150"},
            {"key": "heat",    "label": "Temperature",    "unit": "°C",    "threshold": 40,  "adj_per_unit": "+₹4 per °C above 40"},
            {"key": "traffic", "label": "Traffic Events", "unit": "events","threshold": 0,   "adj_per_unit": "+₹2 per event"},
            {"key": "history", "label": "Claim History",  "unit": "claims","threshold": 0,   "adj_per_unit": "-₹3 per claim-free week (max -₹15)"},
            {"key": "trust",   "label": "Trust Score",    "unit": "score", "threshold": 60,  "adj_per_unit": "-₹8 if >80, -₹4 if >60"},
        ],
    }
