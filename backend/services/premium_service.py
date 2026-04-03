"""
Premium calculation engine — mirrors the frontend usePremium.js logic
so the server and client always agree on pricing.
"""

from models.premium import PremiumInput, PremiumResult

BASE_PREMIUM = 58


def calculate_premium(v: PremiumInput) -> PremiumResult:
    adj_rain    = round((v.rain - 50) / 10) * 3 if v.rain > 50 else 0
    adj_aqi     = round((v.aqi - 150) / 50) * 3 if v.aqi > 150 else 0
    adj_heat    = (v.heat - 40) * 4            if v.heat > 40 else 0
    adj_traffic = v.traffic * 2
    disc_history = -min(v.history * 3, 15)
    disc_trust   = -8 if v.trust > 80 else (-4 if v.trust > 60 else 0)

    weekly = max(20, BASE_PREMIUM + adj_rain + adj_aqi + adj_heat + adj_traffic + disc_history + disc_trust)

    return PremiumResult(
        weekly_premium=weekly,
        max_weekly_payout=weekly * 10,
        adjustments={
            "base": BASE_PREMIUM,
            "rainfall_adj": adj_rain,
            "aqi_adj": adj_aqi,
            "heatwave_adj": adj_heat,
            "traffic_adj": adj_traffic,
            "history_discount": disc_history,
            "trust_discount": disc_trust,
        },
    )
