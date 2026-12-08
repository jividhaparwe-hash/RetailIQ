
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

DB_PATH = DATA_DIR / "retailiq.db"


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_db():
    connection = get_connection()
    cursor = connection.cursor()

    try:
        # Create products table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS products (
                product_id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_name TEXT NOT NULL,
                category TEXT NOT NULL,
                selling_price REAL NOT NULL CHECK (selling_price > 0),
                purchase_price REAL NOT NULL DEFAULT 0,
                stock_quantity INTEGER NOT NULL CHECK (stock_quantity >= 0),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Safely add purchase_price to older databases
        cursor.execute("PRAGMA table_info(products)")
        product_columns = [
            column[1] for column in cursor.fetchall()
        ]

        if "purchase_price" not in product_columns:
            cursor.execute("""
                ALTER TABLE products
                ADD COLUMN purchase_price REAL NOT NULL DEFAULT 0
            """)

        # Create sales table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sales (
                sale_id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL CHECK (quantity > 0),
                unit_price REAL NOT NULL,
                unit_cost REAL NOT NULL DEFAULT 0,
                total_amount REAL NOT NULL,
                sale_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (product_id)
                    REFERENCES products(product_id)
            )
        """)
       
        cursor.execute("PRAGMA table_info(products)")
        product_columns = [
            column[1] for column in cursor.fetchall()
        ]

        if "subcategory" not in product_columns:
            cursor.execute("""
                ALTER TABLE products
                ADD COLUMN subcategory TEXT NOT NULL DEFAULT ''
            """)
 

        # Safely add unit_cost to older databases
        cursor.execute("PRAGMA table_info(sales)")
        sales_columns = [
            column[1] for column in cursor.fetchall()
        ]

        if "unit_cost" not in sales_columns:
            cursor.execute("""
                ALTER TABLE sales
                ADD COLUMN unit_cost REAL NOT NULL DEFAULT 0
            """)

        # Invoice records
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS invoices (
                invoice_id TEXT PRIMARY KEY,
                customer_name TEXT NOT NULL,
                customer_phone TEXT,
                subtotal REAL NOT NULL DEFAULT 0,
                total_amount REAL NOT NULL DEFAULT 0,
                invoice_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Link existing sales table to invoices.
        # Existing sales records remain unchanged.
        cursor.execute("PRAGMA table_info(sales)")
        sales_columns = [
            column[1] for column in cursor.fetchall()
        ]

        if "invoice_id" not in sales_columns:
            cursor.execute("""
                ALTER TABLE sales
                ADD COLUMN invoice_id TEXT
            """)
        # Customer records
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_name TEXT NOT NULL,
                phone TEXT,
                email TEXT,
                address TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

       

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                expense_id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                description TEXT,
                amount REAL NOT NULL CHECK (amount > 0),
                expense_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Link invoices to customer records
        cursor.execute("PRAGMA table_info(invoices)")
        invoice_columns = [
            column[1] for column in cursor.fetchall()
        ]

        if "customer_id" not in invoice_columns:
            cursor.execute("""
                ALTER TABLE invoices
                ADD COLUMN customer_id INTEGER
            """)

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
def rename_products():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE products
        SET product_name = CASE product_id
            WHEN 3 THEN 'Shirts - 800'
            WHEN 9 THEN 'Shirts - 700'
            WHEN 4 THEN 'Shoes - 1000'
            WHEN 5 THEN 'Shoes - 1500'
        END
        WHERE product_id IN (3, 9, 4, 5)
    """)

    connection.commit()
    connection.close()


def reset_data():
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("DELETE FROM sales")
        cursor.execute("DELETE FROM products")

        connection.commit()
        print("RetailIQ data reset successfully!")

    except Exception:
        connection.rollback()
        raise

    finally:
       connection.close()