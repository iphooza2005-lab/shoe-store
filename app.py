import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

st.set_page_config(page_title="SNEAKER SALES COMMAND CENTER", layout="wide")

st.title("👟 SNEAKER STORE ANALYTICS DASHBOARD")
st.write("Premium Sneaker Business Intelligence | Nike • Adidas • Puma • New Balance")

# ----------------- LOAD DATA -----------------
def load_data():
    file_path = 'sneaker_sales.csv'
    if not os.path.exists(file_path):
        initial_data = pd.DataFrame({
            "Date": ["2024-01-10", "2024-01-15"],
            "Brand": ["Nike", "Adidas"],
            "Model": ["Air Max 270", "Ultraboost"],
            "Category": ["Running", "Running"],
            "Quantity": [15, 10],
            "Unit Price": [4500, 5200],
            "Region": ["Bangkok", "Chiang Mai"]
        })
        initial_data.to_csv(file_path, index=False)
    return pd.read_csv(file_path)

df = load_data()

# ----------------- SIDEBAR -----------------
menu = st.sidebar.radio("🏬 STORE CONTROL PANEL", [
    "1️⃣ Manage Inventory",
    "2️⃣ Sales Quality Check",
    "3️⃣ Clean Sales Data",
    "4️⃣ Business Insights",
    "5️⃣ Security Overview",
    "6️⃣ Sales Visualization"
])

# ----------------- SECTION 1 -----------------
if menu == "1️⃣ Manage Inventory":
    st.header("📦 Sneaker Inventory Management")

    with st.expander("➕ Add New Sneaker Sale"):
        with st.form("add_form", clear_on_submit=True):
            c1, c2, c3 = st.columns(3)
            new_date = c1.date_input("Sale Date")
            new_brand = c2.selectbox("Brand", ["Nike", "Adidas", "Puma", "New Balance"])
            new_model = c3.text_input("Model Name")
            new_cat = c1.selectbox("Category", ["Running", "Basketball", "Lifestyle", "Training"])
            new_qty = c2.number_input("Quantity Sold", min_value=1)
            new_price = c3.number_input("Price per Pair (THB)", min_value=1000)
            new_reg = c1.selectbox("Region", ["Bangkok", "Chiang Mai", "Phuket", "Khon Kaen"])

            if st.form_submit_button("CONFIRM SALE"):
                new_row = pd.DataFrame([[str(new_date), new_brand, new_model, new_cat, new_qty, new_price, new_reg]],
                                       columns=df.columns)
                df = pd.concat([df, new_row], ignore_index=True)
                df.to_csv('sneaker_sales.csv', index=False)
                st.success("✅ Sale recorded successfully!")
                st.rerun()

# ----------------- SECTION 2 -----------------
elif menu == "2️⃣ Sales Quality Check":
    st.header("🔍 Sales Data Quality Inspection")

    if st.button("Run Diagnostic"):
        null_rows = df[df.isnull().any(axis=1)]
        if not null_rows.empty:
            st.error("❌ Incomplete sales records detected")
            st.dataframe(null_rows)
        else:
            st.success("✅ All sales records complete")

        duplicate_rows = df[df.duplicated()]
        if not duplicate_rows.empty:
            st.warning("⚠️ Duplicate transactions found")
            st.dataframe(duplicate_rows)
        else:
            st.success("✅ No duplicate transactions")

# ----------------- SECTION 3 -----------------
elif menu == "3️⃣ Clean Sales Data":
    st.header("🧹 Data Cleaning System")

    if st.button("Execute Cleaning"):
        df_clean = df.drop_duplicates()
        df_clean = df_clean[(df_clean['Quantity'] > 0) & (df_clean['Unit Price'] > 0)]
        df_clean['Date'] = pd.to_datetime(df_clean['Date'], errors='coerce')
        df_clean = df_clean.dropna(subset=['Date'])

        st.session_state['df_clean'] = df_clean
        st.success("🚀 Data cleaning completed")
        st.dataframe(df_clean)

# ----------------- SECTION 4 -----------------
elif menu == "4️⃣ Business Insights":
    st.header("📊 Sneaker Business Insights")

    if 'df_clean' in st.session_state:
        data = st.session_state['df_clean'].copy()
        data['Total_Sales'] = data['Quantity'] * data['Unit Price']

        brand_sales = data.groupby('Brand')['Total_Sales'].sum().sort_values(ascending=False).reset_index()
        st.subheader("🏆 Top Performing Brand")
        st.table(brand_sales)

        top_model = data.groupby('Model')['Quantity'].sum().sort_values(ascending=False).head(5).reset_index()
        st.subheader("🔥 Top 5 Best-Selling Models")
        st.table(top_model)

        region_sales = data.groupby('Region')['Total_Sales'].sum().reset_index()
        st.subheader("🌍 Regional Revenue")
        st.table(region_sales)

    else:
        st.warning("⚠️ Please clean data before analysis")

# ----------------- SECTION 5 -----------------
elif menu == "5️⃣ Security Overview":
    st.header("🛡️ Store Data Security Policy")

    st.info("""
🔐 Access Levels:
• Admin – Full Control
• Manager – Sales & Reports
• Staff – Add Sales Only
""")

# ----------------- SECTION 6 -----------------
elif menu == "6️⃣ Sales Visualization":
    st.header("📈 Sneaker Sales Dashboard")

    if 'df_clean' in st.session_state:
        data = st.session_state['df_clean'].copy()
        data['Total_Sales'] = data['Quantity'] * data['Unit Price']
        data['Month'] = pd.to_datetime(data['Date']).dt.to_period('M').astype(str)

        monthly = data.groupby('Month')['Total_Sales'].sum().reset_index()

        fig1, ax1 = plt.subplots()
        sns.lineplot(data=monthly, x='Month', y='Total_Sales', marker='o', ax=ax1)
        ax1.set_title("Monthly Revenue Trend")
        st.pyplot(fig1)

        brand = data.groupby('Brand')['Total_Sales'].sum().reset_index()

        fig2, ax2 = plt.subplots()
        sns.barplot(data=brand, x='Brand', y='Total_Sales', ax=ax2)
        ax2.set_title("Revenue by Brand")
        st.pyplot(fig2)

    else:
        st.warning("⚠️ Clean data required before visualization")