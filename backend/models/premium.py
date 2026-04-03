from pydantic import BaseModel


class PremiumInput(BaseModel):
    rain: float    = 82
    aqi: float     = 218
    heat: float    = 36
    trust: float   = 87
    history: int   = 3
    traffic: int   = 1


class PremiumResult(BaseModel):
    weekly_premium: int
    max_weekly_payout: int
    adjustments: dict
