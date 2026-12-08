
import streamlit as st


def show_dashboard(sales, format_rupees, load_data):

    # --------------------------------------------------
    # 1. PREMIUM DASHBOARD DESIGN
    # --------------------------------------------------

    st.markdown("""
    <style>

    /* Main application background */
    .stApp,
    [data-testid="stAppViewContainer"] {
        background-color: #F3F5F9 !important;
    }

    /* Top header */
    [data-testid="stHeader"] {
        background-color: #F3F5F9 !important;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #14213D !important;
    }

    [data-testid="stSidebar"] * {
        color: white;
    }

    /* Dashboard heading */
    .ri-heading {
        color: #14213D;
        font-size: 30px;
        font-weight: 750;
        margin-bottom: 4px;
    }

    .ri-subheading {
        color: #778399;
        font-size: 14px;
        margin-bottom: 25px;
    }

    /* Section headings */
    .ri-section {
        color: #14213D;
        font-size: 19px;
        font-weight: 700;
        margin-top: 12px;
        margin-bottom: 15px;
    }

    </style>
    """, unsafe_allow_html=True)

    # --------------------------------------------------
    # 2. DASHBOARD HEADING
    # --------------------------------------------------

    st.markdown(
        '<div class="ri-heading">Business Overview</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="ri-subheading">'
        'Welcome to RetailIQ — Your business at a glance'
        '</div>',
        unsafe_allow_html=True
    )

    # --------------------------------------------------
    # 3. SALES CALCULATIONS
    # --------------------------------------------------

    total_revenue = (
        sales["total_amount"].sum()
        if not sales.empty else 0
    )

    gross_profit = (
        sales["profit"].sum()
        if not sales.empty else 0
    )

    total_orders = len(sales)

    products_sold = (
        sales["quantity"].sum()
        if not sales.empty else 0
    )

    # --------------------------------------------------
    # 4. EXPENSE CALCULATION
    # --------------------------------------------------

    expense_data = load_data("""
        SELECT COALESCE(SUM(amount), 0) AS total_expenses
        FROM expenses
    """)

    total_expenses = float(
        expense_data.iloc[0]["total_expenses"]
    )

    # --------------------------------------------------
    # 5. NET PROFIT
    # --------------------------------------------------

    net_profit = gross_profit - total_expenses

    # --------------------------------------------------
    # 6. METRIC CARD FUNCTION
    # --------------------------------------------------

    def metric_card(title, value, accent):

        st.markdown(
            f"""
            <div style="background-color: {accent};
                        padding: 25px;
                        border-radius: 12px;
                        color: white;">
                <h3>{title}</h3>
                <h2>{value}</h2>
            </div>
            """,
            unsafe_allow_html=True
        )
    # --------------------------------------------------
    # 7. FINANCIAL OVERVIEW
    # --------------------------------------------------

    st.markdown(
        '<div class="ri-section">Financial Overview</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        metric_card(
            "Total Revenue",
            format_rupees(total_revenue),
            "#16A6A1"
        )

    with col2:
        metric_card(
            "Gross Profit",
            format_rupees(gross_profit),
            "#8B7CF6"
        )

    with col3:
        metric_card(
            "Total Expenses",
            format_rupees(total_expenses),
            "#F0A43A"
        )

    # --------------------------------------------------
    # 8. SALES OVERVIEW
    # --------------------------------------------------

    st.markdown(
        '<div class="ri-section">Sales Overview</div>',
        unsafe_allow_html=True
    )

    col4, col5, col6 = st.columns(3)

    with col4:
        metric_card(
            "Net Profit",
            format_rupees(net_profit),
            "#16A6A1"
        )

    with col5:
        metric_card(
            "Total Orders",
            f"{int(total_orders):,}",
            "#477DE0"
        )

    with col6:
        metric_card(
            "Products Sold",
            f"{int(products_sold):,}",
            "#D27BCB"
        )
