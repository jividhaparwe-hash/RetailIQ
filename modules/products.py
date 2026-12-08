
import streamlit as st


def show_products(get_connection, load_data):

    st.header("📦 Product Management")

    # ----------------------------------
    # 1. ADD NEW PRODUCT
    # ----------------------------------

    st.subheader("Add New Product")

    with st.form("add_product_form"):

        product_name = st.text_input("Product Name")

        category = st.selectbox(
            "Main Category",
            ["Clothing", "Footwear"]
        )

        subcategory = st.selectbox(
            "Subcategory",
            ["Men", "Women", "Kids"]
        )

        purchase_price = st.number_input(
            "Purchase Price (₹)",
            min_value=0.0,
            step=1.0
        )

        selling_price = st.number_input(
            "Selling Price (₹)",
            min_value=0.01,
            step=1.0
        )

        stock_quantity = st.number_input(
            "Initial Stock Quantity",
            min_value=0,
            step=1
        )

        add_product = st.form_submit_button("Add Product")

    if add_product:

        if not product_name.strip():
            st.error("Please enter the product name.")

        else:
            connection = get_connection()

            try:
                connection.execute(
                    """
                    INSERT INTO products (
                        product_name,
                        category,
                        subcategory,
                        purchase_price,
                        selling_price,
                        stock_quantity
                    )
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        product_name.strip(),
                        category,
                        subcategory,
                        purchase_price,
                        selling_price,
                        int(stock_quantity)
                    )
                )

                connection.commit()
                st.success("Product added successfully!")
                st.rerun()

            except Exception as error:
                st.error(f"Could not add product: {error}")

            finally:
                connection.close()

    # ----------------------------------
    # 2. LOAD PRODUCTS
    # ----------------------------------

    st.divider()
    st.subheader("Product List")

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
        ORDER BY product_name
    """)

    if products.empty:
        st.info("No products added yet.")

    else:

        # ----------------------------------
        # 3. SEARCH PRODUCTS
        # ----------------------------------

        search_text = st.text_input(
            "Search Product"
        )

        filtered_products = products.copy()

        if search_text.strip():
            filtered_products = filtered_products[
                filtered_products["product_name"]
                .str.contains(
                    search_text,
                    case=False,
                    na=False
                )
            ]

        # ----------------------------------
        # 4. DISPLAY PRODUCTS
        # ----------------------------------

        st.dataframe(
            filtered_products,
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            f"Showing {len(filtered_products)} products"
        )


