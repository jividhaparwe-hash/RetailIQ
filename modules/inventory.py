

import streamlit as st


def show_inventory(get_connection, load_data, format_rupees):

    st.header("📦 Inventory Management")

    products = load_data("""
        SELECT *
        FROM products
        ORDER BY product_id DESC
    """)

    if products.empty:
        st.info("No products available. Add products first.")
        return

    # 1. UPDATE PRODUCT STOCK AND PRICES
    st.subheader("Update Product Details")

    product_options = {
        f"{row.product_name} (ID: {row.product_id})": row.product_id
        for row in products.itertuples()
    }

    selected_product = st.selectbox(
        "Select Product",
        options=list(product_options.keys())
    )

    selected_id = product_options[selected_product]

    selected_row = products[
        products["product_id"] == selected_id
    ].iloc[0]

    with st.form("update_inventory_form"):

        purchase_price = st.number_input(
            "Purchase Price (₹)",
            min_value=0.0,
            value=float(selected_row["purchase_price"]),
            step=1.0
        )

        selling_price = st.number_input(
            "Selling Price (₹)",
            min_value=0.01,
            value=float(selected_row["selling_price"]),
            step=1.0
        )

        stock_quantity = st.number_input(
            "Available Stock",
            min_value=0,
            value=int(selected_row["stock_quantity"]),
            step=1
        )

        update_button = st.form_submit_button(
            "Update Product"
        )

        if update_button:

            connection = get_connection()

            try:
                connection.execute(
                    """
                    UPDATE products
                    SET purchase_price = ?,
                        selling_price = ?,
                        stock_quantity = ?
                    WHERE product_id = ?
                    """,
                    (
                        purchase_price,
                        selling_price,
                        int(stock_quantity),
                        selected_id
                    )
                )

                connection.commit()
                st.success("Product updated successfully!")
                st.rerun()

            except Exception as error:
                st.error(f"Update failed: {error}")

            finally:
                connection.close()

    # 2. LOW STOCK ALERTS
    st.divider()
    st.subheader("⚠️ Low Stock Alerts")

    threshold = st.number_input(
        "Low stock threshold",
        min_value=1,
        value=10,
        step=1
    )

    low_stock = products[
        products["stock_quantity"] < threshold
    ]

    if not low_stock.empty:

        st.warning(
            f"{len(low_stock)} products have low stock."
        )

        st.dataframe(
            low_stock[
                [
                    "product_name",
                    "category",
                    "stock_quantity"
                ]
            ],
            use_container_width=True,
            hide_index=True
        )

    else:
        st.success("All products have sufficient stock.")

    # 3. COMPLETE STOCK OVERVIEW
    st.divider()
    st.subheader("Complete Inventory")

    st.dataframe(
        products[
            [
                "product_id",
                "product_name",
                "category",
                "purchase_price",
                "selling_price",
                "stock_quantity"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )
