# Carbon_Footprint_Dashboard.py

import streamlit as st
import pymongo
import pandas as pd
from utils import carbon_footprint  # your utils.py with carbon_footprint function
from tensorflow.keras.models import load_model

# --- Load your trained model ---
@st.cache_resource  # caches the model so it doesn't reload every rerun
def load_fv_model(path):
    return load_model(path)

model = load_fv_model(r"C:\Users\hp\fruits_veggies_model.h5")

# --- Restrict access ---
if "logged_in" not in st.session_state or not st.session_state.logged_in:
    st.error("🔒 Please log in first to access this page.")
    st.stop()

# --- Page styling ---
st.markdown("""
    <style>
    .stApp {
        background-color: #e0ffff;
    }
    </style>
""", unsafe_allow_html=True)

st.title("Carbon Footprint Dashboard")

# --- MongoDB Connection ---
client = pymongo.MongoClient(
    "mongodb+srv://User_App:food_expiry_password_0605@cluster0.pt3uwk6.mongodb.net/food_user_db"
)
db = client["food_user_db"]
food_collection = db["food_collection"]

# --- Fetch metadata from all users ---
metadata_list = []
for user in food_collection.find({}):
    for md in user.get("metadata", []):
        # Ensure required fields exist
        if all(k in md for k in ["model_class", "transport_type", "distance_travelled"]):
            # Add default weight if missing
            if "weight" not in md:
                md["weight"] = 1
            metadata_list.append(md)

if not metadata_list:
    st.info("No metadata available yet.")
    st.stop()

# --- Create DataFrame ---
df = pd.DataFrame(metadata_list)

# --- Calculate carbon footprint ---
df["carbon_kgCO2"] = df.apply(
    lambda x: carbon_footprint(x["transport_type"], x["distance_travelled"], x["weight"]), axis=1
)

# --- Summary ---
st.subheader("Carbon Footprint Summary")
st.write(f"**Total Carbon Footprint:** {df['carbon_kgCO2'].sum():.2f} kg CO2")
st.write(f"**Average per item:** {df['carbon_kgCO2'].mean():.2f} kg CO2")

# --- Carbon footprint per fruit/vegetable ---
st.subheader("Carbon Footprint by Fruit/Vegetable")
cf_per_fruit = df.groupby("model_class")["carbon_kgCO2"].sum()
st.dataframe(cf_per_fruit.round(2))

# --- Bar Chart ---
st.subheader("Carbon Footprint Chart")
st.bar_chart(cf_per_fruit)

# --- Pie Chart ---
st.subheader("Carbon Footprint Contribution")
import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(6, 6))
cf_per_fruit.plot.pie(autopct="%1.1f%%", ax=ax, ylabel="")
st.pyplot(fig)

# --- Optional: Table of top 5 highest footprint items ---
st.subheader("Top 5 Items with Highest Carbon Footprint")
st.dataframe(df.sort_values("carbon_kgCO2", ascending=False).head(5))


