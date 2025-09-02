import streamlit as st
import pymongo
import bcrypt #A library to hash passwords
import base64
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image
import numpy as np

# Load your trained model (do this only once)
model = load_model(r"C:\Users\hp\fruits_veggies_model.h5", compile=False)

# Define class labels based on your training
class_labels = ['.git',
    'bitter_gourd_fresh', 'bitter_gourd_rotten',
    'brinjal_fresh', 'brinjal_rotten',
    'cabage_rotten', 'cabbage_fresh',
    'capsicum_fresh', 'capsicum_rotten',
    'carrot_fresh', 'carrot_rotten',
    'cauliflower_fresh', 'cauliflower_rotten',
    'chillies_fresh', 'chillies_rotten',
    'cucumber_fresh', 'cucumber_rotten',
    'custard_apple_fresh', 'custard_apple_rotten',
    'grapes_fresh', 'grapes_rotten',
    'guava_fresh', 'guava_rotten',
    'onion_fresh', 'onion_rotten',
    'potato_fresh', 'potato_rotten',
    'spinach_fresh', 'spinach_rotten',
    'tomato_fresh', 'tomato_rotten',
    'watermelon_fresh', 'watermelon_rotten'
]

if "logged_in" not in st.session_state: #Streamlit runs like a "stateless app" — every time you click a button or refresh, the script runs from top to bottom.
    st.session_state.logged_in = False #To "remember" things (like if the user is logged in), Streamlit provides a session_state, which acts like a small memory storage.``
    st.session_state.user = None

if not st.session_state.logged_in:
    # Load image and convert to base64
    with open("HTML_CSS/4.png", "rb") as f:
        data = f.read()
        encoded = base64.b64encode(data).decode()

# Inject CSS with base64 image
    st.markdown(
        f"""
        <style>
        .stApp 
        {{
            background-image: url("data:image/png;base64,{encoded}");
            background-size: cover;
            background-position: center;
            background-attachment: fixed;
        }}

        /* Make all text white */
        .stApp p:not(.stButton button),.stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5, .stApp h6,.stApp label:not(.stButton button),.stApp div:not(.stButton button),.stApp a:not(.stButton button),.stRadio label:not(.stButton button),.stCheckbox label:not(.stButton button),.stSelectbox label:not(.stButton button)
        {{
            color: white !important;
        }}

    /* Transparent button */
        .stButton button {{
            background: transparent !important;
            border: 2px solid white !important;   /* white border for visibility */
            color: white !important;              /* white text */
            border-radius: 8px;                   /* rounded corners */
            padding: 0.5em 1em;
            font-weight: bold;
        }}
   

     /* Optional: make inputs white text too */
        .stTextInput input, .stTextInput textarea {{
            color: black !important;
        }}


        </style>
        """,
        unsafe_allow_html=True
    )
else:
    # Light aqua background for other pages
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

    st.title("Dashboard")
    st.write("Now you can access other  pages.")


client = pymongo.MongoClient("mongodb+srv://User_App:food_expiry_password_0605@cluster0.pt3uwk6.mongodb.net/food_user_db")
db = client["food_user_db"]
food_collection = db["food_collection"]

def signup_user(username, email, password):
    if food_collection.find_one({"email": email}):
        return False, "Email already registered!"
    hashed_pw = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())
    food_collection.insert_one({"username": username, "email": email, "password": hashed_pw})
    return True, "Signup successful! Please login."

def login_user(email, password):
    user = food_collection.find_one({"email": email})
    if user and bcrypt.checkpw(password.encode("utf-8"), user["password"]):
        return True, user
    return False, None

def switch_tab(tab_name):
    st.session_state.active_tab = tab_name
    st.rerun()

st.title("Welcome To Food Expiry App")


if "active_tab" not in st.session_state:
    st.session_state.active_tab = "Login"  # default tab

if not st.session_state.logged_in:
    tab_choice = st.radio(
        "Choose an option:",
        ["Login", "Signup"],
        index=["Login", "Signup"].index(st.session_state.active_tab),
        key="tab_radio"
    )


    if tab_choice == "Login":
        st.subheader("Login")
        email = st.text_input("Email", key="login_email")
        password = st.text_input("Password", type="password", key="login_password") 
        col1, col2 = st.columns([1, 1])  # two columns: button + link
        with col1:       
            if st.button("Login"):
                success, user = login_user(email, password)
                if success:
                    st.session_state.logged_in = True
                    st.session_state.user = user
                    st.success(f"Welcome back, {user['username']}! ")
                    st.rerun()
                else:
                    st.error("Invalid email or password")
        with col2:
            st.markdown("<p style='margin-top:8px;'><a href='#' style='text-decoration:none;color:black;'>Stuck at login? Reset your password in just a click.Kindly check the box to proceed.</a></p>",unsafe_allow_html=True)
        if st.checkbox("Forget Password?"):
            st.subheader("Reset Password")
            reset_email = st.text_input("Enter your registered Email", key="reset_email")
            new_password = st.text_input("Enter new password", type="password", key="new_password")
            reset_btn = st.button("Reset Password")

            if reset_btn:
                user = food_collection.find_one({"email": reset_email})
                if user:
                    hashed_pw = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt())
                    food_collection.update_one({"email": reset_email}, {"$set": {"password": hashed_pw}})
                    st.success("Password updated successfully . Please log in again.")
                else:
                    st.error("No account found with this email ")

    elif tab_choice == "Signup":
        st.subheader("Signup")
        username = st.text_input("Username", key="signup_username")
        signup_email = st.text_input("Email", key="signup_email")
        signup_password = st.text_input("Password", type="password", key="signup_password")
        col1, col2 = st.columns([1, 1])
        with col1:
            if st.button("Signup"):
                success, msg = signup_user(username, signup_email, signup_password)
                if success:
                    st.success("Account created successfully.")
                else:
                    st.error("Please try again.")
        with col2:
            # Switch to Login tab link
            st.markdown("<p style='margin-top:8px;'><a href='#' style='text-decoration:none;color:black;'>Already have a account.Proceed with Login.</a></p>",unsafe_allow_html=True)    
else:
    st.success(f"You are logged in as {st.session_state.user['username']}")
    
    if st.button("Logout"):
        st.session_state.logged_in = False
        st.session_state.user = None
        st.rerun()

    st.write("Now you can navigate to the other pages from sidebar!")

    # --- Metadata Input Section ---
    st.header("Enter Metadata for Analysis")
    harvest_date = st.date_input("Harvest Date")
    purchase_date = st.date_input("Purchase Date")
    storage_temp = st.number_input("Storage Temperature (°C)")
    storage_humidity = st.number_input("Storage Humidity (%)")
    transport_type = st.selectbox("Transport Type", ["Truck", "Train", "Air"])
    distance_travelled = st.number_input("Distance Travelled (km)")

    # --- Image Upload Section ---
    st.header("Upload Image of Fruit/Vegetable")
    uploaded_file = st.file_uploader("Choose an image...", type=["jpg", "jpeg", "png"])

    if uploaded_file is not None:
        st.image(uploaded_file, caption='Uploaded Image', use_column_width=True)

        from tensorflow.keras.preprocessing import image
        import numpy as np

        img = image.load_img(uploaded_file, target_size=(224, 224))
        img_array = image.img_to_array(img) / 255.0
        img_array = np.expand_dims(img_array, axis=0)

        pred = model.predict(img_array)
        class_idx = np.argmax(pred)
        st.success(f"Prediction: {class_labels[class_idx]}")


    # --- Save Metadata ---
    if st.button("Submit Metadata"):
        # Properly closed dictionary
        metadata_entry = {
            "harvest_date": str(harvest_date),
            "purchase_date": str(purchase_date),
            "storage_temp": storage_temp,
            "storage_humidity": storage_humidity,
            "transport_type": transport_type,
            "distance_travelled": distance_travelled
        }

        food_collection.update_one(
            {"email": st.session_state.user["email"]},
            {"$push": {"metadata": metadata_entry}}
        )
        st.success("Metadata saved successfully!")
