import streamlit as st
import pymongo
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from datetime import datetime

model = load_model(r"C:\Users\hp\fruits_veggies_model.h5")


# --- Restrict access ---
if "logged_in" not in st.session_state or not st.session_state.logged_in:
    st.error("🔒 Please log in first to access this page.")
    st.stop()

st.markdown(
    """
    <style>
    .stApp {
        background-color: #e0ffff;
    }
    </style>
    """,
    unsafe_allow_html=True
)

st.title("Supply Chain Impact")

# --- MongoDB Connection ---
client = pymongo.MongoClient("mongodb+srv://User_App:food_expiry_password_0605@cluster0.pt3uwk6.mongodb.net/food_user_db")
db = client["food_user_db"]
food_collection = db["food_collection"]

# --- Fetch all metadata ---
data = []
for user in food_collection.find({}):
    for md in user.get("metadata", []):
        if all(key in md for key in ["model_class", "storage_temp", "storage_humidity", "transport_type", "distance_travelled", "harvest_date", "purchase_date"]):
            data.append(md)

if not data:
    st.info("No metadata available yet.")
    st.stop()

# --- Create DataFrame ---
df = pd.DataFrame(data)
df["harvest_date"] = pd.to_datetime(df["harvest_date"])
df["purchase_date"] = pd.to_datetime(df["purchase_date"])
df["days_to_purchase"] = (df["purchase_date"] - df["harvest_date"]).dt.days

# --- Calculate spoilage risk (0-1 scale) ---
def spoilage_risk(row):
    risk = 0
    # Temperature factor: optimal 4-10°C
    if row["storage_temp"] < 4 or row["storage_temp"] > 10:
        risk += 0.3
    # Humidity factor: optimal 85-95%
    if row["storage_humidity"] < 85 or row["storage_humidity"] > 95:
        risk += 0.2
    # Transport type factor
    if row["transport_type"] == "Air":
        risk += 0.1  # high temp variation
    elif row["transport_type"] == "Truck" and row["distance_travelled"]>200:
        risk += 0.2
    # Days factor: >5 days increases risk
    if row["days_to_purchase"] > 5:
        risk += 0.2
    # Clamp risk 0-1
    return min(risk, 1.0)

df["spoilage_risk"] = df.apply(spoilage_risk, axis=1)

# --- Heatmap Data ---
heatmap_data = df.groupby("model_class")["spoilage_risk"].mean().sort_values(ascending=False).to_frame()

st.subheader("Spoilage Risk Heatmap by Fruit/Vegetable")
plt.figure(figsize=(8,6))
sns.heatmap(heatmap_data, annot=True, cmap="YlOrRd", linewidths=0.5)
plt.title("Average Spoilage Risk (0=Low, 1=High)")
st.pyplot(plt)

# --- Recommendations ---
st.subheader("Supply Chain Recommendations")
for fruit in df["model_class"].unique():
    fruit_risk = df[df["model_class"]==fruit]["spoilage_risk"].mean()
    st.markdown(f"**{fruit.title()}**:")
    st.write(f"- Average spoilage risk: {fruit_risk:.2f}")
    if fruit_risk > 0.5:
        st.warning("High spoilage risk! Consider:")
        st.write("  - Improve temperature control in storage")
        st.write("  - Maintain optimal humidity (85-95%)")
        st.write("  - Reduce transportation distance or use faster transport")
        st.write("  - Minimize days between harvest and purchase")
    else:
        st.success("Supply chain conditions are acceptable")
