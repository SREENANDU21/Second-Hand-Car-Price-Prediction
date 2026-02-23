import pandas as pd
import numpy as np
import joblib
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from xgboost import XGBRegressor
from sklearn.metrics import mean_absolute_error, r2_score

# Load Dataset
df = pd.read_csv('kerala_used_cars.csv')

# Feature Separation
X = df.drop(columns=['resale_price'])
y = df['resale_price']

# Train-Test Split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Preprocessing Pipeline
categorical_features = ['company', 'model', 'fuel_type']
numerical_features = ['year', 'original_price', 'accident_score', 'repair_cost', 'km_driven']

preprocessor = ColumnTransformer(
    transformers=[
        ('num', StandardScaler(), numerical_features),
        ('cat', OneHotEncoder(handle_unknown='ignore'), categorical_features)
    ])

# Models to Train
models = {
    'Linear Regression': LinearRegression(),
    'Random Forest': RandomForestRegressor(n_estimators=100, random_state=42),
    'XGBoost': XGBRegressor(n_estimators=100, learning_rate=0.1, random_state=42)
}

best_model = None
best_r2 = -float('inf')
results = {}

print("Training Models...")
for name, model in models.items():
    pipeline = Pipeline(steps=[('preprocessor', preprocessor),
                               ('model', model)])
    
    pipeline.fit(X_train, y_train)
    y_pred = pipeline.predict(X_test)
    
    mae = mean_absolute_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)
    
    results[name] = {'MAE': mae, 'R2': r2}
    print(f"{name} -> MAE: INR {mae:,.2f}, R2: {r2:.4f}")
    
    if r2 > best_r2:
        best_r2 = r2
        best_model = pipeline

# Save Best Model
joblib.dump(best_model, 'car_price_model.pkl')
print(f"\nBest Model Saved: {best_model.named_steps['model']} with R²: {best_r2:.4f}")
