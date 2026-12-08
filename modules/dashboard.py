
import streamlit as st


def show_dashboard(sales, format_rupees, load_data):

    st.header("📈 Business Overview")

    # Sales calculations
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

    # Expense calculation
    expense_data = load_data("""
        SELECT COALESCE(SUM(amount), 0) AS total_expenses
        FROM expenses
    """)

    total_expenses = float(
        expense_data.iloc[0]["total_expenses"]
    )

    # Net profit after expenses
    net_profit = gross_profit - total_expenses

    # Display metrics
    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Revenue",
        format_rupees(total_revenue)
    )

    col2.metric(
        "Gross Profit",
        format_rupees(gross_profit)
    )

    col3.metric(
        "Total Expenses",
        format_rupees(total_expenses)
    )

    col4, col5, col6 = st.columns(3)

    col4.metric(
        "Net Profit",
        format_rupees(net_profit)
    )

    col5.metric("Total Orders", int(total_orders))

    col6.metric("Products Sold", int(products_sold))
