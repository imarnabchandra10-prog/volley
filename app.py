import streamlit as st
from pymongo import MongoClient
import bcrypt

# -------------------------------------------------
# Connect to MongoDB using Streamlit Secrets
# -------------------------------------------------
mongo_url = st.secrets["mongo"]["url"]
client = MongoClient(mongo_url)
db = client["shopping_portal"]
users = db["users"]
products = db["products"]
orders = db["orders"]

# -------------------------------------------------
# Helper Functions
# -------------------------------------------------
def create_user(username, password, role):
    if users.find_one({"username": username}):
        st.warning("User already exists!")
        return
    hashed_pw = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
    users.insert_one({"username": username, "password": hashed_pw, "role": role})
    st.success(f"✅ User '{username}' created as {role}")

def login_user(username, password):
    user = users.find_one({"username": username})
    if user and bcrypt.checkpw(password.encode('utf-8'), user["password"]):
        return user
    return None

# -------------------------------------------------
# Admin Page
# -------------------------------------------------
def admin_page():
    st.title("🛍 Admin Dashboard")
    st.subheader("Manage Users & Products")

    with st.expander("➕ Create New User"):
        new_user = st.text_input("Username")
        new_pass = st.text_input("Password", type="password")
        role = st.selectbox("Role", ["user", "admin"])
        if st.button("Create User"):
            create_user(new_user, new_pass, role)

    with st.expander("📦 Add New Product"):
        pname = st.text_input("Product Name")
        price = st.number_input("Price", min_value=0)
        if st.button("Add Product"):
            if pname:
                products.insert_one({"name": pname, "price": price})
                st.success(f"✅ Product '{pname}' added successfully!")
            else:
                st.warning("Enter a valid product name")

    st.write("### 🧾 Product List")
    for prod in products.find():
        st.write(f"• {prod['name']} — ₹{prod['price']}")

# -------------------------------------------------
# User Page
# -------------------------------------------------
def user_page(username):
    st.title(f"Welcome, {username} 👋")
    st.subheader("🛒 Shop Products")

    product_list = list(products.find())
    if not product_list:
        st.info("No products available yet.")
        return

    cart = []
    for p in product_list:
        col1, col2 = st.columns([3, 1])
        with col1:
            st.write(f"{p['name']}** — ₹{p['price']}")
        with col2:
            if st.button(f"Add {p['name']} to Cart", key=p['_id']):
                cart.append(p)

    if st.button("🛍 Place Order"):
        if cart:
            for c in cart:
                orders.insert_one({"username": username, "product": c["name"], "price": c["price"]})
            st.success("✅ Order placed successfully!")
        else:
            st.warning("Your cart is empty!")

    st.write("### 🧾 Your Orders")
    user_orders = list(orders.find({"username": username}))
    if user_orders:
        for o in user_orders:
            st.write(f"- {o['product']} — ₹{o['price']}")
    else:
        st.info("You haven’t placed any orders yet.")

# -------------------------------------------------
# Login Page
# -------------------------------------------------
def login_page():
    st.title("🛒 Shopping Portal Login")
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        user = login_user(username, password)
        if user:
            st.session_state["user"] = user
            st.success(f"Welcome {user['username']}!")
        else:
            st.error("Invalid username or password")

# -------------------------------------------------
# Main App
# -------------------------------------------------
def main():
    st.sidebar.title("Navigation")

    if "user" not in st.session_state:
        login_page()
    else:
        user = st.session_state["user"]
        if st.sidebar.button("Logout"):
            del st.session_state["user"]
            st.success("Logged out successfully!")
            st.experimental_rerun()

        if user["role"] == "admin":
            admin_page()
        else:
            user_page(user["username"])

if _name_ == "_main_":
    main()