import pandas as pd
import numpy as np
import random

# Constants
NUM_SAMPLES = 2500
YEARS = list(range(2010, 2025))
FUEL_TYPES = ['Petrol', 'Diesel']
COMPANIES = {
    'Maruti Suzuki': ['Swift', 'Alto', 'Baleno', 'Dzire', 'Brezza', 'Ertiga'],
    'Hyundai': ['i20', 'Creta', 'Verna', 'Grand i10', 'Venue', 'Santro'],
    'Toyota': ['Innova', 'Fortuner', 'Etios', 'Glanza', 'Yaris'],
    'Tata': ['Nexon', 'Tiago', 'Harrier', 'Safari', 'Altroz'],
    'Honda': ['City', 'Amaze', 'Jazz', 'WR-V', 'Civic'],
    'Mahindra': ['XUV500', 'Thar', 'Scorpio', 'Bolero', 'XUV300']
}

# Base prices for models (approximate initial launch price range)
BASE_PRICES = {
    'Swift': (5.5, 8.5), 'Alto': (3.5, 5.0), 'Baleno': (6.5, 9.5), 'Dzire': (6.0, 9.0), 'Brezza': (8.0, 12.0), 'Ertiga': (8.5, 13.0),
    'i20': (7.0, 11.0), 'Creta': (10.0, 18.0), 'Verna': (9.0, 15.0), 'Grand i10': (5.5, 8.0), 'Venue': (7.5, 12.5), 'Santro': (4.0, 6.5),
    'Innova': (16.0, 26.0), 'Fortuner': (30.0, 45.0), 'Etios': (6.5, 9.5), 'Glanza': (7.0, 10.0), 'Yaris': (9.0, 14.0),
    'Nexon': (7.5, 13.0), 'Tiago': (5.0, 7.5), 'Harrier': (14.0, 22.0), 'Safari': (15.0, 24.0), 'Altroz': (6.5, 10.0),
    'City': (11.0, 16.0), 'Amaze': (6.5, 10.0), 'Jazz': (7.5, 10.5), 'WR-V': (9.0, 12.0), 'Civic': (18.0, 24.0),
    'XUV500': (13.0, 20.0), 'Thar': (10.0, 16.0), 'Scorpio': (12.0, 18.0), 'Bolero': (9.0, 12.0), 'XUV300': (8.0, 13.0)
}

# Helper to get fuel type distribution (Kerala prefers Diesel for SUVs/MUVs)
def get_fuel_type(model):
    if model in ['Innova', 'Fortuner', 'Harrier', 'Safari', 'Scorpio', 'XUV500', 'Bolero', 'Thar']:
        return np.random.choice(['Diesel', 'Petrol'], p=[0.9, 0.1])
    elif model in ['Creta', 'Brezza', 'Nexon', 'Venue', 'Ertiga']:
        return np.random.choice(['Diesel', 'Petrol'], p=[0.6, 0.4])
    else:
        return np.random.choice(['Petrol', 'Diesel'], p=[0.8, 0.2])

data = []

for _ in range(NUM_SAMPLES):
    company = random.choice(list(COMPANIES.keys()))
    model = random.choice(COMPANIES[company])
    year = random.choice(YEARS)
    
    # Original Price (in Lakhs -> converted to Rupees)
    price_range = BASE_PRICES[model]
    original_price_lakhs = np.random.uniform(price_range[0], price_range[1])
    original_price = int(original_price_lakhs * 100000)
    
    fuel_type = get_fuel_type(model)
    
    # KM Driven
    age = 2025 - year
    avg_km_per_year = np.random.randint(8000, 20000)
    km_driven = age * avg_km_per_year + np.random.randint(-5000, 5000)
    km_driven = max(1000, km_driven)  # Minimum 1000 km
    
    # Accident Stats
    accident_prob = np.random.random()
    if accident_prob > 0.85: # 15% chance of accident history
        accident_score = np.random.randint(2, 10)
        repair_cost = np.random.randint(20000, 500000) * (accident_score / 10)
    else:
        accident_score = 1 # No accident
        repair_cost = 0

    # Flood Impact (Kerala specific)
    flood_impact = 0
    if year <= 2018 and np.random.random() < 0.15: # 2018 floods
        flood_impact = 1
    
    # Resale Price Calculation Logic
    depreciation_rate = 0.08 if fuel_type == 'Diesel' else 0.10 # Diesel holds better value
    if model in ['Innova', 'Fortuner', 'Thar']: # High demand models
        depreciation_rate -= 0.03
        
    value = original_price * ((1 - depreciation_rate) ** age)
    
    # Penalties
    km_penalty = (km_driven / 100000) * 0.15 * value # 15% value loss per 1L km
    accident_penalty = (accident_score - 1) * 0.12 * value # 12% value loss per accident point
    repair_penalty = repair_cost * 0.5 # 50% of repair cost deducted
    flood_penalty = 0.30 * value if flood_impact else 0 # 30% drop for flood cars
    
    resale_price = value - km_penalty - accident_penalty - repair_penalty - flood_penalty
    resale_price = max(50000, resale_price) # Minimum scrap value
    
    data.append([company, model, year, original_price, accident_score, repair_cost, km_driven, fuel_type, int(resale_price)])

df = pd.DataFrame(data, columns=['company', 'model', 'year', 'original_price', 'accident_score', 'repair_cost', 'km_driven', 'fuel_type', 'resale_price'])

# Save to CSV
df.to_csv('kerala_used_cars.csv', index=False)
print("Dataset generated: kerala_used_cars.csv with", len(df), "records.")
