import streamlit as st
import pandas as pd
import numpy as np
import joblib
import os

# Page Configuration
st.set_page_config(page_title="Kerala Used Car Price Predictor", page_icon="🚗", layout="wide")

# Custom CSS
st.markdown("""
    <style>
    .main {
        background-color: #f5f5f5;
    }
    .stButton>button {
        background-color: #ff4b4b;
        color: white;
        font-weight: bold;
    }
    </style>
    """, unsafe_allow_html=True)

# Load Model
@st.cache_resource
def load_model():
    model_path = 'car_price_model.pkl'
    if not os.path.exists(model_path):
        st.error(f"Error: Model file '{model_path}' not found! Please ensure it is pushed to the repository.")
        return None
    try:
        return joblib.load(model_path)
    except Exception as e:
        st.error(f"Error loading model: {e}")
        return None

model = load_model()

if model is None:
    st.stop()

# Header
st.title("🚗 Second-Hand Car Price Prediction - Kerala Market")
st.markdown("Predict the resale value of your car based on Kerala market trends (Diesel dominance, flood impact risk, etc.)")

# Load Dataset for Dropdown Options (to be dynamic)
# In a real scenario, we might want to load this from a config or the CSV unique values
# For now, we will hardcode the options based on our generation script logic to ensure matching categories
COMPANIES = {
    'Maruti Suzuki': ['Swift', 'Alto', 'Baleno', 'Dzire', 'Brezza', 'Ertiga'],
    'Hyundai': ['i20', 'Creta', 'Verna', 'Grand i10', 'Venue', 'Santro'],
    'Toyota': ['Innova', 'Fortuner', 'Etios', 'Glanza', 'Yaris'],
    'Tata': ['Nexon', 'Tiago', 'Harrier', 'Safari', 'Altroz'],
    'Honda': ['City', 'Amaze', 'Jazz', 'WR-V', 'Civic'],
    'Mahindra': ['XUV500', 'Thar', 'Scorpio', 'Bolero', 'XUV300']
}

# Sidebar - User Inputs
st.sidebar.header("📝 Enter Vehicle Details")

company = st.sidebar.selectbox("Brand", list(COMPANIES.keys()))
car_model = st.sidebar.selectbox("Model", COMPANIES[company])
year = st.sidebar.slider("Year of Manufacture", 2010, 2024, 2018)
original_price = st.sidebar.number_input("Original Purchase Price (₹)", min_value=300000, max_value=6000000, value=800000, step=10000)
km_driven = st.sidebar.number_input("Kilometers Driven", min_value=1000, max_value=300000, value=50000, step=500)
fuel_type = st.sidebar.radio("Fuel Type", ["Petrol", "Diesel"])

st.sidebar.subheader("⚠ Condition & History")
accident_score = st.sidebar.slider("Accident History (1=None, 10=Major)", 1, 10, 1)
repair_cost = st.sidebar.number_input("Total Repair Cost (₹)", min_value=0, value=0, step=5000)

if accident_score == 1:
    repair_cost = 0 # Force repair cost to 0 if no accident

# Prediction Logic
if st.sidebar.button("Predict Resale Price"):
    # Create Dataframe for Input
    input_data = pd.DataFrame({
        'company': [company],
        'model': [car_model],
        'year': [year],
        'original_price': [original_price],
        'accident_score': [accident_score],
        'repair_cost': [repair_cost],
        'km_driven': [km_driven],
        'fuel_type': [fuel_type]
    })
    
    # Predict
    prediction = model.predict(input_data)[0]
    
    # Display Result
    st.subheader(f"💰 Predicted Resale Price: ₹ {int(prediction):,}")
    
    # Comparison Logic (Dummy comparison for visual)
    # Estimate market range (± 5-10%)
    lower_bound = int(prediction * 0.95)
    upper_bound = int(prediction * 1.05)
    st.info(f"Market Range Estimate: ₹ {lower_bound:,} - ₹ {upper_bound:,}")
    
    # Feature Importance Visualization (Pre-calculated or extracted from model if possible)
    # Extracting feature importance from pipeline is tricky because of OneHotEncoder
    # We will show a static insight instead
    st.markdown("### 📊 Market Insights")
    st.write(f"- **Depreciation Analysis**: A {2025-year} year old {company} {car_model} retains about {int(prediction/original_price*100)}% of its value.")
    
    if fuel_type == 'Diesel':
        st.success("✅ Diesel cars in Kerala generally hold better resale value due to high demand for SUVs and long-distance travel.")
    else:
        st.warning("ℹ Petrol cars typically depreciates slightly faster than Diesel variants in the used car market.")
        
    if accident_score > 3:
        st.error(f"⚠ Accident history (Score: {accident_score}) has significantly impacted the valuation.")


