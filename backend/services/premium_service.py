"""
Premium calculation engine — uses scikit-learn ML model if available.
"""
import os

from models.premium import PremiumInput, PremiumResult

BASE_PREMIUM = 58

# For now, disable ML model loading to avoid dependency issues
ml_lib_ready = False
rf_model = None

print("ML libraries disabled for initial setup - using heuristic fallback")

def calculate_premium(v: PremiumInput) -> PremiumResult:
    # 1. Scikit-Learn ML Path (if model exists)
    if ml_lib_ready and rf_model is not None:
        # Construct the exact [rain, aqi, heat, traffic, history, trust] feature array
        features = np.array([[v.rain, v.aqi, v.heat, v.traffic, v.history, v.trust]])
        
        # Scikit-learn outputs an array, take the first prediction and round it
        predicted_premium = float(rf_model.predict(features)[0])
        weekly = max(20, round(predicted_premium))
        
        return PremiumResult(
            weekly_premium=weekly,
            max_weekly_payout=weekly * 10,
            adjustments={
                "base": BASE_PREMIUM,
                "ai_adjusted": True,
                "model": "RandomForestRegressor"
            },
        )
    
    # 2. Heuristic Fallback Path (old static engine logic)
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
            "ai_adjusted": False
        },
    )
