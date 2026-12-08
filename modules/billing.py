
import streamlit as st
from datetime import datetime
import uuid
from modules.invoice import generate_invoice_pdf


def show_billing(get_connection, load_data):

    # --------------------------------
    # SESSION STATE
    # --------------------------------

    if "retailiq_cart" not in st.session_state:
        st.session_state.retailiq_cart = []

    if "retailiq_last_invoice" not in st.session_state:
        st.session_state.retailiq_last_invoice = None

    cart = st.session_state.retailiq_cart

    st.header("🧾 RetailIQ Billing System")

    # --------------------------------
    # LOAD PRODUCTS
    # --------------------------------

    products = load_data("""
        SELECT
            product_id,
            product_name,
            category,
            subcategory,
            purchase_price,
            selling_price,
            stock_quantity
        FROM products
        WHERE stock_quantity > 0
        ORDER BY category, subcategory, product_name
    """)

    # --------------------------------
    # ADD PRODUCTS TO BILL
    # --------------------------------

    st.subheader("Add Products")

    if products.empty:
        st.warning("No products are currently in stock.")

    else:

        product_ids = products["product_id"].tolist()

        product_rows = {
            int(row["product_id"]): row
            for _, row in products.iterrows()
        }

        selected_id = st.selectbox(
            "Select Product",
            product_ids,
            format_func=lambda pid: (
                f'{product_rows[pid]["product_name"]} - '
                f'{product_rows[pid]["category"]} / '
                f'{product_rows[pid]["subcategory"]} '
                f'(Stock: {int(product_rows[pid]["stock_quantity"])})'
            )
        )

        selected_product = product_rows[selected_id]

        quantity = st.number_input(
            "Quantity",
            min_value=1,
            max_value=int(selected_product["stock_quantity"]),
            value=1,
            step=1
        )

        if st.button("Add to Bill"):

            existing = next(
                (
                    item for item in cart
                    if item["product_id"] == selected_id
                ),
                None
            )

            new_quantity = int(quantity)

            if existing:
                new_quantity += existing["quantity"]

            if new_quantity > int(selected_product["stock_quantity"]):

                st.error("Not enough stock available.")

            else:

                if existing:
                    existing["quantity"] = new_quantity

                else:
                    cart.append({
                        "product_id": int(selected_id),
                        "product_name": selected_product["product_name"],
                        "category": selected_product["category"],
                        "subcategory": selected_product["subcategory"],
                        "quantity": int(quantity),
                        "unit_price": float(selected_product["selling_price"]),
                        "unit_cost": float(selected_product["purchase_price"])
                    })

                st.rerun()

    # --------------------------------
    # CURRENT BILL
    # --------------------------------

    st.divider()
    st.subheader("Current Bill")

    if cart:

        for index, item in enumerate(cart):

            line_total = item["quantity"] * item["unit_price"]

            st.write(
                f'**{item["product_name"]}** '
                f'({item["category"]} / {item["subcategory"]}) — '
                f'{item["quantity"]} × ₹{item["unit_price"]:.2f} '
                f'= ₹{line_total:.2f}'
            )

        total = sum(
            item["quantity"] * item["unit_price"]
            for item in cart
        )

        st.metric("Bill Total", f"₹{total:,.2f}")

        # --------------------------------
        # REMOVE PRODUCTS
        # --------------------------------

        remove_options = list(range(len(cart)))

        remove_index = st.selectbox(
            "Select an item to remove",
            remove_options,
            format_func=lambda i: (
                f'{cart[i]["product_name"]} '
                f'({cart[i]["category"]} / {cart[i]["subcategory"]})'
            ),
            key="billing_remove_item"
        )

        if st.button("Remove Selected Item"):
            cart.pop(remove_index)
            st.rerun()

        if st.button("Clear Entire Bill"):
            st.session_state.retailiq_cart = []
            st.rerun()

        # --------------------------------
        # CUSTOMER DETAILS
        # --------------------------------

        st.divider()
        st.subheader("Customer Details")

        customers = load_data("""
            SELECT customer_id, customer_name, phone
            FROM customers
            ORDER BY customer_name
        """)

        customer_options = [None] + (
            customers["customer_id"].tolist()
            if not customers.empty else []
        )

        selected_customer = st.selectbox(
            "Select Customer",
            customer_options,
            format_func=lambda cid: (
                "Walk-in Customer"
                if cid is None
                else customers.loc[
                    customers["customer_id"] == cid,
                    "customer_name"
                ].iloc[0]
            )
        )

        if selected_customer is None:

            customer_id = None
            customer_name = st.text_input("Customer Name")
            customer_phone = st.text_input("Customer Phone")

        else:

            customer_id = int(selected_customer)

            selected_row = customers[
                customers["customer_id"] == selected_customer
            ].iloc[0]

            customer_name = selected_row["customer_name"]
            customer_phone = selected_row["phone"] or ""

            st.write("Customer:", customer_name)
            st.write("Phone:", customer_phone)

        # --------------------------------
        # GENERATE INVOICE
        # --------------------------------

        if st.button("Generate Invoice", type="primary"):

            if not customer_name.strip():

                st.error("Please enter the customer name.")

            else:

                connection = get_connection()

                try:

                    connection.execute("BEGIN IMMEDIATE")

                    invoice_id = (
                        "INV-"
                        + datetime.now().strftime("%Y%m%d-%H%M%S")
                        + "-"
                        + uuid.uuid4().hex[:6].upper()
                    )

                    subtotal = sum(
                        item["quantity"] * item["unit_price"]
                        for item in cart
                    )

                    customer_phone = str(
                        customer_phone or ""
                    ).strip()

                    invoice_date = datetime.now().strftime(
                        "%d-%m-%Y %H:%M"
                    )

                    connection.execute(
                        """
                        INSERT INTO invoices (
                            invoice_id,
                            customer_id,
                            customer_name,
                            customer_phone,
                            subtotal,
                            total_amount
                        )
                        VALUES (?, ?, ?, ?, ?, ?)
                        """,
                        (
                            invoice_id,
                            customer_id,
                            customer_name.strip(),
                            customer_phone,
                            subtotal,
                            subtotal
                        )
                    )

                    invoice_items = []

                    for item in cart:

                        product = connection.execute(
                            """
                            SELECT stock_quantity
                            FROM products
                            WHERE product_id = ?
                            """,
                            (item["product_id"],)
                        ).fetchone()

                        if product is None:
                            raise ValueError(
                                f'{item["product_name"]} no longer exists.'
                            )

                        if product[0] < item["quantity"]:
                            raise ValueError(
                                f'Insufficient stock for {item["product_name"]}.'
                            )

                        connection.execute(
                            """
                            INSERT INTO sales (
                                product_id,
                                quantity,
                                unit_price,
                                unit_cost,
                                total_amount,
                                invoice_id
                            )
                            VALUES (?, ?, ?, ?, ?, ?)
                            """,
                            (
                                item["product_id"],
                                item["quantity"],
                                item["unit_price"],
                                item["unit_cost"],
                                item["quantity"] * item["unit_price"],
                                invoice_id
                            )
                        )

                        connection.execute(
                            """
                            UPDATE products
                            SET stock_quantity = stock_quantity - ?
                            WHERE product_id = ?
                            """,
                            (
                                item["quantity"],
                                item["product_id"]
                            )
                        )

                        invoice_items.append(dict(item))

                    connection.commit()

                    # --------------------------------
                    # CREATE INVOICE TEXT
                    # --------------------------------

                    invoice_text = (
                        "RETAILIQ - SALES INVOICE\n"
                        "================================\n"
                        f"Invoice Number: {invoice_id}\n"
                        f"Date: {invoice_date}\n"
                        f"Customer: {customer_name.strip()}\n"
                        f"Phone: {customer_phone}\n"
                        "================================\n"
                    )

                    for item in invoice_items:

                        line_total = (
                            item["quantity"] * item["unit_price"]
                        )

                        invoice_text += (
                            f'\n{item["product_name"]}\n'
                            f'Category: {item["category"]} / {item["subcategory"]}\n'
                            f'Quantity: {item["quantity"]}\n'
                            f'Price: ₹{item["unit_price"]:.2f}\n'
                            f'Total: ₹{line_total:.2f}\n'
                        )

                    invoice_text += (
                        "\n================================\n"
                        f"GRAND TOTAL: ₹{subtotal:,.2f}\n"
                        "================================\n"
                        "Thank you for shopping with us!"
                    )

                    # --------------------------------
                    # SAVE LAST INVOICE IN SESSION
                    # --------------------------------

                    st.session_state.retailiq_last_invoice = {
                        "invoice_id": invoice_id,
                        "date": invoice_date,
                        "customer_name": customer_name.strip(),
                        "customer_phone": customer_phone,
                        "total": subtotal,
                        "subtotal": subtotal,
                        "items": invoice_items,
                        "text": invoice_text
                    }

                    st.session_state.retailiq_cart = []

                    st.success("Invoice generated successfully!")
                    st.rerun()

                except Exception as error:

                    connection.rollback()
                    st.error(f"Billing failed: {error}")

                finally:

                    connection.close()

    else:

        st.info("Your bill is empty. Add products to begin.")

    # --------------------------------
    # LAST GENERATED INVOICE
    # --------------------------------

    last_invoice = st.session_state.retailiq_last_invoice

    if last_invoice:

        st.divider()
        st.subheader("Latest Generated Invoice")

        st.write("Invoice Number:", last_invoice["invoice_id"])
        st.write("Customer:", last_invoice["customer_name"])

        st.metric(
            "Invoice Total",
            f'₹{last_invoice["total"]:,.2f}'
        )

        st.download_button(
            "Download Invoice",
            data=last_invoice["text"],
            file_name=f'{last_invoice["invoice_id"]}.txt',
            mime="text/plain"
        )

        st.download_button(
            "Download PDF Invoice",
            data=generate_invoice_pdf(last_invoice),
            file_name=f'{last_invoice["invoice_id"]}.pdf',
            mime="application/pdf"
        )

