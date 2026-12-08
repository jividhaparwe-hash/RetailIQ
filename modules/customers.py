
import streamlit as st


def show_customers(get_connection, load_data):

    st.header("👥 Customer Management")

    # --------------------------------
    # 1. ADD CUSTOMER
    # --------------------------------
    st.subheader("Add New Customer")

    with st.form("add_customer_form"):

        name = st.text_input("Customer Name")
        phone = st.text_input("Phone Number")
        email = st.text_input("Email Address")
        address = st.text_area("Address")

        submitted = st.form_submit_button("Add Customer")

        if submitted:

            if not name.strip():
                st.error("Customer name is required.")

            else:
                connection = get_connection()

                try:
                    if phone.strip():
                        existing = connection.execute(
                            """
                            SELECT customer_id
                            FROM customers
                            WHERE phone = ?
                            """,
                            (phone.strip(),)
                        ).fetchone()

                        if existing:
                            st.error(
                                "A customer with this phone number already exists."
                            )
                            st.stop()

                    connection.execute(
                        """
                        INSERT INTO customers (
                            customer_name,
                            phone,
                            email,
                            address
                        )
                        VALUES (?, ?, ?, ?)
                        """,
                        (
                            name.strip(),
                            phone.strip(),
                            email.strip(),
                            address.strip()
                        )
                    )

                    connection.commit()
                    st.success("Customer added successfully!")
                    st.rerun()

                except Exception as error:
                    st.error(f"Could not add customer: {error}")

                finally:
                    connection.close()

    # --------------------------------
    # 2. LOAD CUSTOMERS
    # --------------------------------
    st.divider()
    st.subheader("Customer Directory")

    customers = load_data("""
        SELECT *
        FROM customers
        ORDER BY customer_id DESC
    """)

    if customers.empty:
        st.info("No customers registered yet.")
        return

    # --------------------------------
    # 3. CUSTOMER SEARCH
    # --------------------------------
    search = st.text_input(
        "Search Customer",
        placeholder="Search by name or phone..."
    )

    filtered = customers.copy()

    if search.strip():

        search_value = search.strip()

        filtered = filtered[
            filtered["customer_name"].str.contains(
                search_value,
                case=False,
                na=False
            )
            |
            filtered["phone"].str.contains(
                search_value,
                case=False,
                na=False
            )
        ]

    st.metric("Total Registered Customers", len(customers))

    st.dataframe(
        filtered[
            [
                "customer_id",
                "customer_name",
                "phone",
                "email",
                "address"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )

    # --------------------------------
    # 4. EDIT CUSTOMER
    # --------------------------------
    st.divider()
    st.subheader("Edit Customer")

    customer_ids = filtered["customer_id"].tolist()

    if customer_ids:

        selected_id = st.selectbox(
            "Select Customer",
            customer_ids,
            format_func=lambda cid: (
                f'{customers.loc[customers["customer_id"] == cid, "customer_name"].iloc[0]} '
                f'(ID: {cid})'
            )
        )

        selected = customers[
            customers["customer_id"] == selected_id
        ].iloc[0]

        with st.form("edit_customer_form"):

            new_name = st.text_input(
                "Customer Name",
                value=str(selected["customer_name"])
            )

            new_phone = st.text_input(
                "Phone Number",
                value=str(selected["phone"] or "")
            )

            new_email = st.text_input(
                "Email Address",
                value=str(selected["email"] or "")
            )

            new_address = st.text_area(
                "Address",
                value=str(selected["address"] or "")
            )

            update = st.form_submit_button("Save Changes")

            if update:

                if not new_name.strip():
                    st.error("Customer name is required.")

                else:
                    connection = get_connection()

                    try:
                        if new_phone.strip():
                            duplicate = connection.execute(
                                """
                                SELECT customer_id
                                FROM customers
                                WHERE phone = ?
                                AND customer_id != ?
                                """,
                                (new_phone.strip(), selected_id)
                            ).fetchone()

                            if duplicate:
                                st.error(
                                    "This phone number belongs to another customer."
                                )
                                st.stop()

                        connection.execute(
                            """
                            UPDATE customers
                            SET customer_name = ?,
                                phone = ?,
                                email = ?,
                                address = ?
                            WHERE customer_id = ?
                            """,
                            (
                                new_name.strip(),
                                new_phone.strip(),
                                new_email.strip(),
                                new_address.strip(),
                                selected_id
                            )
                        )

                        connection.commit()
                        st.success("Customer updated successfully!")
                        st.rerun()

                    except Exception as error:
                        st.error(f"Update failed: {error}")

                    finally:
                        connection.close()

    # --------------------------------
    # 5. CUSTOMER PURCHASE HISTORY
    # --------------------------------
    st.divider()
    st.subheader("Customer Purchase History")

    history = load_data(
        """
        SELECT
            invoice_id,
            customer_name,
            total_amount,
            invoice_date
        FROM invoices
        WHERE customer_id = ?
        ORDER BY invoice_date DESC
        """,
        (selected_id,)
    )

    if history.empty:
        st.info(
            "No linked invoices found for this customer yet. "
            "We'll connect billing to customer records next."
        )
    else:
        st.dataframe(
            history,
            use_container_width=True,
            hide_index=True
        )

        st.metric(
            "Total Customer Spending",
            f'₹{history["total_amount"].sum():,.2f}'
        )
