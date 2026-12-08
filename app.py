import sqlite3
import pandas as pd
import streamlit as st
from datetime import date, timedelta
from modules.dashboard import show_dashboard
from database.db import init_db, get_connection
from modules.products import show_products
from modules.inventory import show_inventory
from modules.billing import show_billing
from modules.customers import show_customers
from modules.accounting import show_accounting

# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="RetailIQ | Business Intelligence",
    page_icon="📊",
    layout="wide"
)

init_db()


# --------------------------------------------------
# PREMIUM RETAILIQ BUTTON STYLING
# --------------------------------------------------


# --------------------------------------------------
# RETAILIQ PREMIUM COLOURFUL UI
# --------------------------------------------------


st.markdown("""
<style>

/* --------------------------------
   RETAILIQ GLOBAL DESIGN
-------------------------------- */

html, body, [class*="css"] {
    font-family: "Inter", "Segoe UI", sans-serif !important;
}

.stApp,
[data-testid="stAppViewContainer"] {
    background: linear-gradient(
        135deg,
        #F0F4FF,
        #FDF2FA,
        #EAFBFA
    ) !important;
}

/* Main content spacing */
.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* Headings */
h1 {
    color: #14213D !important;
    font-weight: 800 !important;
    letter-spacing: -0.7px;
}

h2, h3 {
    color: #233653 !important;
    font-weight: 700 !important;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: #14213D !important;
}

/* Buttons */
.stButton > button {
    background: linear-gradient(135deg, #16A6A1, #477DE0);
    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    font-weight: 650 !important;
    transition: all 0.25s ease !important;
    box-shadow: 0 4px 12px rgba(22,166,161,0.18);
}

.stButton > button:hover {
    transform: translateY(-3px);
    box-shadow: 0 8px 18px rgba(71,125,224,0.25);
}

/* Input fields */
.stTextInput input,
.stNumberInput input,
.stDateInput input {
    border-radius: 10px !important;
}

/* Select boxes */
.stSelectbox [data-baseweb="select"] {
    border-radius: 10px !important;
}

/* Download buttons */
.stDownloadButton > button {
    background: #8B7CF6 !important;
    color: white !important;
    border-radius: 10px !important;
    border: none !important;
}

/* Smooth transitions */
.stButton > button,
.stDownloadButton > button,
[data-testid="stMetric"] {
    transition: all 0.25s ease-in-out;
}

</style>
""", unsafe_allow_html=True)



# --------------------------------------------------
# 2. HELPER FUNCTIONS
# --------------------------------------------------

def load_data(query, params=()):
    connection = get_connection()

    try:
        return pd.read_sql_query(query, connection, params=params)
    finally:
        connection.close()


def format_rupees(value):
    return f"₹{float(value):,.2f}"


# --------------------------------------------------
# 3. APPLICATION HEADER
# --------------------------------------------------

st.title("📊 RetailIQ")

st.subheader(
    "Retail Sales & Inventory Intelligence Platform"
)

st.markdown(
    """
    Welcome to **RetailIQ**.

    Manage products, track inventory, record sales and
    understand your retail business performance from one place.
    """
)

st.divider()


# --------------------------------------------------
# 4. LOAD DATA
# --------------------------------------------------

products = load_data("""
    SELECT *
    FROM products
    ORDER BY product_id DESC
""")

sales = load_data("""
    SELECT
        sales.sale_id,
        sales.product_id,
        products.product_name,
        products.category,
        sales.quantity,
        sales.unit_price,
        sales.unit_cost,
        sales.total_amount,
        sales.sale_date,
        (sales.unit_price - sales.unit_cost)
            * sales.quantity AS profit
    FROM sales
    JOIN products
        ON sales.product_id = products.product_id
    ORDER BY sales.sale_id DESC
""")
# SALES DATE FILTER

filter_option = st.selectbox(
    "Select Dashboard Period",
    ["All Time", "Today", "Last 7 Days", "This Month", "Custom Range"]
)

if not sales.empty:

    sales_dates = pd.to_datetime(sales["sale_date"]).dt.date

    if filter_option == "Today":
        sales = sales[sales_dates == date.today()]

    elif filter_option == "Last 7 Days":
        start_date = date.today() - timedelta(days=6)
        sales = sales[sales_dates >= start_date]

    elif filter_option == "This Month":
        sales = sales[
            (pd.to_datetime(sales["sale_date"]).dt.year == date.today().year) &
            (pd.to_datetime(sales["sale_date"]).dt.month == date.today().month)
        ]

    elif filter_option == "Custom Range":

        col1, col2 = st.columns(2)

        with col1:
            start_date = st.date_input(
                "Start Date",
                value=date.today() - timedelta(days=7)
            )

        with col2:
            end_date = st.date_input(
                "End Date",
                value=date.today()
            )

        if start_date <= end_date:
            sales = sales[
                (sales_dates >= start_date) &
                (sales_dates <= end_date)
            ]
        else:
            st.warning("Start date cannot be after end date.")

# --------------------------------------------------
# 5. BUSINESS DASHBOARD
# --------------------------------------------------

# 5. BUSINESS DASHBOARD
show_dashboard(sales, format_rupees, load_data)

# --------------------------------------------------
# 6. product MANAGEMENT
# --------------------------------------------------

# PRODUCT MANAGEMENT
products = show_products(get_connection, load_data)


# --------------------------------------------------
# 8. UPDATE PRODUCT STOCK AND COST
# --------------------------------------------------


# INVENTORY MANAGEMENT
show_inventory(get_connection, load_data, format_rupees)
# ---10. RECORD SALES TRANSACTIONS
# -----------------------------------------------
# --------------------------------------------------

# 10. SALES AND BILLING
show_billing(get_connection, load_data)
# CUSTOMER MANAGEMENT
show_customers(get_connection, load_data)
show_accounting(get_connection, load_data)

# --------------------------------------------------
# 11. SALES HISTORY
# --------------------------------------------------

st.divider()

st.header("📑 Sales History")

sales = load_data("""
    SELECT
        sales.sale_id,
        products.product_name,
        products.category,
        sales.quantity,
        sales.unit_price,
        sales.unit_cost,
        sales.total_amount,
        (sales.unit_price - sales.unit_cost)
            * sales.quantity AS profit,
        sales.sale_date
    FROM sales
    JOIN products
        ON sales.product_id = products.product_id
    ORDER BY sales.sale_id DESC
""")

if not sales.empty:
    if not sales.empty:

     filter_option = st.selectbox(
        "Filter Sales",
        ["All Time", "Today", "Last 7 Days", "This Month", "Custom Range"]
    )

    if filter_option == "Today":
        sales = sales[
            pd.to_datetime(sales["sale_date"]).dt.date == date.today()
        ]

    elif filter_option == "Last 7 Days":
        start_date = date.today() - timedelta(days=6)
        sales = sales[
            pd.to_datetime(sales["sale_date"]).dt.date >= start_date
        ]

    elif filter_option == "This Month":
        sales_dates = pd.to_datetime(sales["sale_date"])
        sales = sales[
            (sales_dates.dt.year == date.today().year) &
            (sales_dates.dt.month == date.today().month)
        ]
    elif filter_option == "Custom Range":

        col1, col2 = st.columns(2)

        with col1:
            start_date = st.date_input(
                "Start Date",
                value=date.today() - timedelta(days=7)
            )

        with col2:
            end_date = st.date_input(
                "End Date",
                value=date.today()
            )

        if start_date <= end_date:
            sales_dates = pd.to_datetime(sales["sale_date"]).dt.date

            sales = sales[
                (sales_dates >= start_date) &
                (sales_dates <= end_date)
            ]
        else:
            st.warning("Start date cannot be after end date.")    

    if not sales.empty:
        st.dataframe(
            sales,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No sales found for this date range.") 

    st.dataframe(
        sales,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "⬇️ Download Sales Report CSV",
        data=sales.to_csv(index=False).encode("utf-8"),
        file_name="retailiq_sales_report.csv",
        mime="text/csv"
    )

else:
    st.info("No sales transactions recorded yet.")


# --------------------------------------------------
# 12. SALES ANALYTICS
# --------------------------------------------------

st.divider()

st.header("📊 Business Analytics")

if not sales.empty:

    sales["sale_date"] = pd.to_datetime(
        sales["sale_date"],
        errors="coerce"
    )

    valid_sales = sales.dropna(
        subset=["sale_date"]
    ).copy()

    if not valid_sales.empty:

        # Monthly revenue
        st.subheader("Monthly Revenue")

        monthly_revenue = (
            valid_sales
            .set_index("sale_date")
            .resample("MS")["total_amount"]
            .sum()
        )

        st.line_chart(
            monthly_revenue,
            y_label="Revenue (₹)",
            x_label="Month"
        )

    # Best-selling products
    st.subheader("🏆 Best-Selling Products")

    best_sellers = (
        sales.groupby("product_name")["quantity"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
    )

    st.bar_chart(
        best_sellers,
        y_label="Quantity Sold"
    )

    # Category revenue
    st.subheader("📂 Revenue by Category")

    category_revenue = (
        sales.groupby("category")["total_amount"]
        .sum()
        .sort_values(ascending=False)
    )

    st.bar_chart(
        category_revenue,
        y_label="Revenue (₹)"
    )

    # Profit by product
    st.subheader("💹 Profit by Product")

    product_profit = (
        sales.groupby("product_name")["profit"]
        .sum()
        .sort_values(ascending=False)
    )

    st.bar_chart(
        product_profit,
        y_label="Profit (₹)"
    )

else:
    st.info(
        "Record some sales to see business analytics and charts."
    )


# --------------------------------------------------
# 13. FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "RetailIQ | Retail Sales & Inventory Intelligence Platform"
)
