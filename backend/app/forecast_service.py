import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
import joblib
import os
from pathlib import Path

# Setup absolute paths
BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "ev_data.csv"
MODEL_PATH = BASE_DIR / "models" / "ev_model.pkl"

def ensure_data_exists():
    """Creates a sample CSV if one doesn't exist to prevent crashing."""
    if not DATA_PATH.exists():
        os.makedirs(DATA_PATH.parent, exist_ok=True)
        df = pd.DataFrame({
            "battery_level": [90, 85, 80, 75, 70, 65],
            "speed": [60, 65, 55, 70, 60, 50],
            "temperature": [25, 25, 24, 26, 25, 24],
            "energy_consumption": [15, 17, 14, 19, 16, 13]
        })
        df.to_csv(DATA_PATH, index=False)
        print(f"Created sample data at {DATA_PATH}")

def train_and_forecast():
    ensure_data_exists()
    
    # Load data
    df = pd.read_csv(DATA_PATH)
    X = df[["battery_level", "speed", "temperature"]]
    y = df["energy_consumption"]

    # Train (or load) model
    model = RandomForestRegressor(n_estimators=10, random_state=42)
    model.fit(X, y)
    
    # Save model
    os.makedirs(MODEL_PATH.parent, exist_ok=True)
    joblib.dump(model, MODEL_PATH)

    # Get last state for forecast
    last_row = X.iloc[-1:].values
    
    forecast = []
    temp_row = last_row.copy()
    for _ in range(5):
        pred = model.predict(temp_row)[0]
        forecast.append(float(round(pred, 2)))
        temp_row[0][0] -= 2 # Simulate battery usage
        
    return forecast