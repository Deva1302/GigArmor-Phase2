import os
import joblib
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

# Ensure models directory exists
os.makedirs("models", exist_ok=True)

# 1. Synthesize Mock Training Data
# A real scenario would query the Database/Data Warehouse for past weather+payout data.
# Features: [rain (mm), aqi, heat (C), traffic (events), history (claims), trust_score]
np.random.seed(42)
n_samples = 1000

print("Synthesizing dummy data for training...")
X = np.column_stack((
    np.random.uniform(0, 150, n_samples),     # Rain: 0-150mm
    np.random.uniform(50, 400, n_samples),    # AQI: 50-400
    np.random.uniform(25, 48, n_samples),     # Heat: 25-48 C
    np.random.poisson(1, n_samples),          # Traffic events: ~0-4
    np.random.poisson(0.5, n_samples),        # Past claims history
    np.random.normal(75, 10, n_samples)       # Trust Score: ~60-90
))

# Target Variable (Weekly Premium Price)
# We mimic the old heuristic formula + some random noise to simulate real-world pricing
base = 58
y = []
for row in X:
    rain, aqi, heat, traffic, history, trust = row
    
    adj_rain = round((rain - 50) / 10) * 3 if rain > 50 else 0
    adj_aqi = round((aqi - 150) / 50) * 3 if aqi > 150 else 0
    adj_heat = (heat - 40) * 4 if heat > 40 else 0
    adj_traffic = traffic * 2
    disc_history = -min(history * 3, 15)
    disc_trust = -8 if trust > 80 else (-4 if trust > 60 else 0)
    
    premium = max(20, base + adj_rain + adj_aqi + adj_heat + adj_traffic + disc_history + disc_trust)
    # Add random statistical noise to make the ML learn general patterns
    noise = np.random.normal(0, 3) 
    y.append(premium + noise)

y = np.array(y)

# 2. Build the Scikit-Learn Pipeline
print("Building and training Random Forest Pipeline...")
pipeline = Pipeline([
    ("scaler", StandardScaler()),
    ("rf", RandomForestRegressor(n_estimators=100, max_depth=10, random_state=42))
])

# 3. Train the model
pipeline.fit(X, y)
score = pipeline.score(X, y)
print(f"Training Complete. R^2 Score: {score:.3f}")

# 4. Save the model 
model_path = os.path.join("models", "premium_rf_model.joblib")
joblib.dump(pipeline, model_path)
print(f"Successfully exported model to {model_path}.")
