
from database.db import get_connection

def fetch_data(query, params=()):
    connection = get_connection()

    try:
        return connection.execute(query, params).fetchall()
    finally:
        connection.close()
