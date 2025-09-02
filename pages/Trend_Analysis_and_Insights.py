import streamlit as st
import pymongo
import pandas as pd
from datetime import datetime

model = load_model(r"C:\Users\hp\fruits_veggies_model.h5")


# Restrict access
if "logged_in" not in st.session_state or not st.session_state.logged_in:
    st.error("🔒 Please log in first to access this page.")
    st.stop()  # Prevents the rest of the page from loading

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

st.title("Trend Analysis and Insights")

# --- MongoDB Connection ---
client = pymongo.MongoClient("mongodb+srv://User_App:food_expiry_password_0605@cluster0.pt3uwk6.mongodb.net/food_user_db")
db = client["food_user_db"]
food_collection = db["food_collection"]

# --- Fetch all metadata ---
data = []
for user in food_collection.find({}):
    for md in user.get("metadata", []):
        # Ensure all needed fields exist
        if all(key in md for key in ["model_class", "enhanced_freshness", "harvest_date", "purchase_date"]):
            data.append(md)

if not data:
    st.info("No metadata available yet.")
    st.stop()

# --- Create DataFrame ---
df = pd.DataFrame(data)
df["harvest_date"] = pd.to_datetime(df["harvest_date"])
df["purchase_date"] = pd.to_datetime(df["purchase_date"])

# --- Spoilage Rate by Fruit/Vegetable ---
spoilage_counts = df.groupby(["model_class", "enhanced_freshness"]).size().unstack(fill_value=0)
spoilage_rate = spoilage_counts.div(spoilage_counts.sum(axis=1), axis=0) * 100

st.subheader("Spoilage Rate by Fruit/Vegetable")
st.dataframe(spoilage_rate.style.format("{:.2f}"))

# Optional: Bar chart of Rotten percentage per fruit
if "Rotten" in spoilage_rate.columns:
    st.bar_chart(spoilage_rate["Rotten"])
else:
    st.bar_chart(spoilage_rate.iloc[:,0])

# --- Seasonal patterns of spoilage ---
df["month"] = df["purchase_date"].dt.month
monthly_spoilage = df.groupby(["month", "model_class"])["enhanced_freshness"].apply(lambda x: (x=="Rotten").sum())
monthly_spoilage = monthly_spoilage.unstack(fill_value=0)

st.subheader("Monthly Spoilage Patterns")
st.line_chart(monthly_spoilage)

# --- Expected shelf-life ---
df["days_to_purchase"] = (df["purchase_date"] - df["harvest_date"]).dt.days
avg_shelf_life = df[df["enhanced_freshness"]=="Fresh"].groupby("model_class")["days_to_purchase"].mean()

st.subheader("Average Expected Shelf-life (in days)")
st.table(avg_shelf_life.round(1))

# --- Insights for farmers and retailers ---
st.subheader("Insights & Recommendations")
for fruit in df["model_class"].unique():
    fruit_df = df[df["model_class"]==fruit]
    rotten_pct = (fruit_df["enhanced_freshness"]=="Rotten").mean() * 100
    avg_days = fruit_df[fruit_df["enhanced_freshness"]=="Fresh"]["days_to_purchase"].mean()

    st.markdown(f"**{fruit.title()}**:")
    st.write(f"- Rotten rate: {rotten_pct:.2f}%")
    st.write(f"- Average shelf-life: {avg_days:.1f} days")

    if rotten_pct > 20:
        st.warning(f" High spoilage detected for {fruit}. Consider improving storage or faster transportation.")
    else:
        st.success(f" {fruit} spoilage is under control.")

    # Seasonal insight
    month_counts = fruit_df.groupby(fruit_df["purchase_date"].dt.month)["enhanced_freshness"].apply(lambda x: (x=="Rotten").sum())
    high_spoilage_months = month_counts[month_counts > month_counts.mean()].index.tolist()
    if high_spoilage_months:
        st.info(f"High spoilage months for {fruit}: {', '.join([str(m) for m in high_spoilage_months])}")
