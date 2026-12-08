


import streamlit as st


def show_accounting(get_connection, load_data):

    st.header("💰 Expenses & Accounting")

    # ADD NEW EXPENSE
    st.subheader("Add Business Expense")

    with st.form("add_expense_form"):

        category = st.selectbox(
            "Expense Category",
            [
                "Rent",
                "Salary",
                "Electricity",
                "Transport",
                "Internet",
                "Maintenance",
                "Marketing",
                "Packaging",
                "Other"
            ]
        )

        description = st.text_input(
            "Expense Description",
            placeholder="Example: December shop electricity bill"
        )

        amount = st.number_input(
            "Expense Amount (₹)",
            min_value=0.0,
            step=100.0
        )

        expense_date = st.date_input(
            "Expense Date"
        )

        submitted = st.form_submit_button(
            "Save Expense",
            type="primary"
        )

        if submitted:

            if amount <= 0:
                st.error("Please enter an amount greater than zero.")

            else:
                connection = get_connection()

                try:
                    connection.execute(
                        """
                        INSERT INTO expenses (
                            category,
                            description,
                            amount,
                            expense_date
                        )
                        VALUES (?, ?, ?, ?)
                        """,
                        (
                            category,
                            description.strip(),
                            amount,
                            expense_date.isoformat()
                        )
                    )

                    connection.commit()
                    st.success("Expense saved successfully!")
                    st.rerun()

                except Exception as error:
                    connection.rollback()
                    st.error(f"Could not save expense: {error}")

                finally:
                    connection.close()

    # EXPENSE REPORT
    st.divider()
    st.subheader("Expense Records")

    expenses = load_data("""
        SELECT
            expense_id,
            category,
            description,
            amount,
            expense_date
        FROM expenses
        ORDER BY expense_date DESC
    """)

    # EXPENSE FILTERS
    st.divider()
    st.subheader("Filter Expenses")

    if not expenses.empty:

        categories = ["All"] + sorted(
            expenses["category"].dropna().unique().tolist()
        )

        selected_category = st.selectbox(
            "Filter by Category",
            categories
        )

        if selected_category != "All":
            expenses = expenses[
                expenses["category"] == selected_category
            ]

        expenses["expense_date"] = (
            __import__("pandas").to_datetime(
                expenses["expense_date"]
            )
        )

        start_date = st.date_input(
            "Start Date",
            value=expenses["expense_date"].min().date()
        )

        end_date = st.date_input(
            "End Date",
            value=expenses["expense_date"].max().date()
        )

        if start_date > end_date:
            st.error("Start date cannot be after end date.")

        else:
            expenses = expenses[
                (expenses["expense_date"].dt.date >= start_date)
                & (expenses["expense_date"].dt.date <= end_date)
            ]

    if expenses.empty:

        st.info("No expenses recorded yet.")

    else:

        total_expenses = expenses["amount"].sum()

        st.metric(
            "Total Business Expenses",
            f"₹{total_expenses:,.2f}"
        )

        st.dataframe(
            expenses,
            use_container_width=True,
            hide_index=True
        )

        st.subheader("Expenses by Category")

        category_totals = (
            expenses.groupby("category")["amount"]
            .sum()
            .reset_index()
        )

        st.bar_chart(
            category_totals.set_index("category")
        )

    # EDIT EXISTING EXPENSE
    st.divider()
    st.subheader("Edit Expense")

    if not expenses.empty:

        expense_ids = expenses["expense_id"].tolist()

        selected_expense_id = st.selectbox(
            "Select Expense to Edit",
            expense_ids,
            format_func=lambda eid: (
                f'ID {eid} - '
                f'{expenses.loc[expenses["expense_id"] == eid, "category"].iloc[0]} '
                f'(₹{expenses.loc[expenses["expense_id"] == eid, "amount"].iloc[0]:,.2f})'
            )
        )

        selected_expense = expenses[
            expenses["expense_id"] == selected_expense_id
        ].iloc[0]

        with st.form("edit_expense_form"):

            new_category = st.selectbox(
                "Category",
                [
                    "Rent", "Salary", "Electricity",
                    "Transport", "Internet", "Maintenance",
                    "Marketing", "Packaging", "Other"
                ],
                index=[
                    "Rent", "Salary", "Electricity",
                    "Transport", "Internet", "Maintenance",
                    "Marketing", "Packaging", "Other"
                ].index(selected_expense["category"])
                if selected_expense["category"] in [
                    "Rent", "Salary", "Electricity",
                    "Transport", "Internet", "Maintenance",
                    "Marketing", "Packaging", "Other"
                ] else 8
            )

            new_description = st.text_input(
                "Description",
                value=str(selected_expense["description"] or "")
            )

            new_amount = st.number_input(
                "Amount (₹)",
                min_value=0.01,
                value=float(selected_expense["amount"]),
                step=100.0
            )

            save_changes = st.form_submit_button(
                "Update Expense",
                type="primary"
            )

            if save_changes:

                connection = get_connection()

                try:
                    connection.execute(
                        """
                        UPDATE expenses
                        SET category = ?,
                            description = ?,
                            amount = ?
                        WHERE expense_id = ?
                        """,
                        (
                            new_category,
                            new_description.strip(),
                            new_amount,
                            selected_expense_id
                        )
                    )

                    connection.commit()
                    st.success("Expense updated successfully!")
                    st.rerun()

                except Exception as error:
                    connection.rollback()
                    st.error(f"Could not update expense: {error}")

                finally:
                    connection.close()

    else:
        st.info("Add an expense before trying to edit one.")

    # DELETE EXPENSE
    st.divider()
    st.subheader("Delete Expense")

    if not expenses.empty:

        delete_expense_id = st.selectbox(
            "Select Expense to Delete",
            expenses["expense_id"].tolist(),
            format_func=lambda eid: (
                f'ID {eid} - '
                f'{expenses.loc[expenses["expense_id"] == eid, "category"].iloc[0]} '
                f'(₹{expenses.loc[expenses["expense_id"] == eid, "amount"].iloc[0]:,.2f})'
            ),
            key="delete_expense_select"
        )

        confirm_delete = st.checkbox(
            "I confirm that I want to delete this expense."
        )

        if st.button("Delete Expense", type="primary"):

            if not confirm_delete:
                st.warning("Please confirm before deleting.")

            else:
                connection = get_connection()

                try:
                    connection.execute(
                        """
                        DELETE FROM expenses
                        WHERE expense_id = ?
                        """,
                        (delete_expense_id,)
                    )

                    connection.commit()
                    st.success("Expense deleted successfully!")
                    st.rerun()

                except Exception as error:
                    connection.rollback()
                    st.error(f"Could not delete expense: {error}")

                finally:
                    connection.close()

    else:
        st.info("There are no expenses to delete.")


    # MONTHLY EXPENSE REPORT
    st.divider()
    st.subheader("Monthly Expense Report")

    monthly_expenses = load_data("""
        SELECT
            strftime('%Y-%m', expense_date) AS month,
            SUM(amount) AS total_expenses
        FROM expenses
        GROUP BY strftime('%Y-%m', expense_date)
        ORDER BY month
    """)

    if not monthly_expenses.empty:

        st.dataframe(
            monthly_expenses,
            use_container_width=True,
            hide_index=True
        )

        st.bar_chart(
            monthly_expenses.set_index("month")["total_expenses"]
        )

    else:
        st.info("No monthly expense data available yet.")

    # MONTHLY PROFIT AND LOSS REPORT
    st.divider()
    st.subheader("Monthly Profit & Loss Report")

    profit_loss = load_data("""
        SELECT
            month,
            SUM(revenue) AS revenue,
            SUM(product_cost) AS product_cost,
            SUM(expenses) AS expenses,
            SUM(revenue) - SUM(product_cost) AS gross_profit,
            SUM(revenue) - SUM(product_cost) - SUM(expenses)
                AS net_profit
        FROM (
            SELECT
                strftime('%Y-%m', sale_date) AS month,
                SUM(total_amount) AS revenue,
                SUM(quantity * unit_cost) AS product_cost,
                0 AS expenses
            FROM sales
            GROUP BY strftime('%Y-%m', sale_date)

            UNION ALL

            SELECT
                strftime('%Y-%m', expense_date) AS month,
                0 AS revenue,
                0 AS product_cost,
                SUM(amount) AS expenses
            FROM expenses
            GROUP BY strftime('%Y-%m', expense_date)
        )
        GROUP BY month
        ORDER BY month DESC
    """)

    if not profit_loss.empty:

        st.dataframe(
            profit_loss,
            use_container_width=True,
            hide_index=True
        )

        st.subheader("Monthly Net Profit")

        st.bar_chart(
            profit_loss.set_index("month")["net_profit"]
        )

        st.download_button(
            "Download Profit & Loss Report",
            data=profit_loss.to_csv(index=False),
            file_name="retailiq_profit_loss.csv",
            mime="text/csv"
        )

    else:
        st.info("No financial data available yet.")
