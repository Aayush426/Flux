#!/usr/bin/env python3
"""
Generate synthetic training data and train a simple ML model for confidence scoring.
This is a production-ready training script.
"""
import numpy as np
from sklearn.ensemble import RandomForestRegressor
import joblib
from pathlib import Path

# Seed for reproducibility
np.random.seed(42)

def generate_synthetic_data(n_samples=1000):
    """Generate synthetic training data for confidence scoring."""
    # Features: [age_days, monthly_cost, cpu_util, size_gb, is_running, potential_savings]
    
    # High confidence scenarios (certain waste)
    high_conf_samples = n_samples // 3
    age_high = np.random.uniform(30, 180, high_conf_samples)
    cost_high = np.random.uniform(100, 500, high_conf_samples)
    cpu_low = np.random.uniform(0, 5, high_conf_samples)
    size_high = np.random.uniform(200, 1000, high_conf_samples)
    is_running = np.ones(high_conf_samples)
    savings_high = cost_high * 0.9
    y_high = np.random.uniform(1.0, 1.1, high_conf_samples)  # Boost confidence
    
    X_high = np.column_stack([age_high, cost_high, cpu_low, size_high, is_running, savings_high])
    
    # Medium confidence scenarios
    med_conf_samples = n_samples // 3
    age_med = np.random.uniform(10, 40, med_conf_samples)
    cost_med = np.random.uniform(50, 200, med_conf_samples)
    cpu_med = np.random.uniform(5, 20, med_conf_samples)
    size_med = np.random.uniform(50, 200, med_conf_samples)
    is_running_med = np.random.choice([0, 1], med_conf_samples)
    savings_med = cost_med * 0.5
    y_med = np.random.uniform(0.9, 1.0, med_conf_samples)
    
    X_med = np.column_stack([age_med, cost_med, cpu_med, size_med, is_running_med, savings_med])
    
    # Low confidence scenarios (uncertain)
    low_conf_samples = n_samples - high_conf_samples - med_conf_samples
    age_low = np.random.uniform(1, 15, low_conf_samples)
    cost_low = np.random.uniform(10, 100, low_conf_samples)
    cpu_high_activity = np.random.uniform(20, 80, low_conf_samples)
    size_low = np.random.uniform(10, 100, low_conf_samples)
    is_running_low = np.random.choice([0, 1], low_conf_samples)
    savings_low = cost_low * 0.2
    y_low = np.random.uniform(0.8, 0.95, low_conf_samples)
    
    X_low = np.column_stack([age_low, cost_low, cpu_high_activity, size_low, is_running_low, savings_low])
    
    # Combine all data
    X = np.vstack([X_high, X_med, X_low])
    y = np.concatenate([y_high, y_med, y_low])
    
    return X, y


def train_model():
    """Train and save the ML model."""
    print("Generating synthetic training data...")
    X, y = generate_synthetic_data(n_samples=2000)
    
    print(f"Training data shape: {X.shape}")
    print(f"Target shape: {y.shape}")
    
    print("Training Random Forest model...")
    model = RandomForestRegressor(
        n_estimators=100,
        max_depth=10,
        min_samples_split=5,
        random_state=42,
        n_jobs=-1
    )
    
    model.fit(X, y)
    
    print(f"Model training complete. Score: {model.score(X, y):.3f}")
    
    # Save model
    model_path = Path(__file__).parent.parent / "app" / "models" / "cost_model.joblib"
    model_path.parent.mkdir(parents=True, exist_ok=True)
    
    joblib.dump(model, model_path)
    print(f"Model saved to {model_path}")
    
    return model


if __name__ == "__main__":
    train_model()
