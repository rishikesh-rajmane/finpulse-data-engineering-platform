
import os
import psycopg
from dotenv import load_dotenv

# Load database configuration
load_dotenv()

# Read database credentials
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")

try:
    # Connect Python to PostgreSQL
    connection = psycopg.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD
    )

    print("Successfully connected to PostgreSQL!")

    # Create cursor
    cursor = connection.cursor()

    # Execute SQL query
    cursor.execute("""
        SELECT
            current_database(),
            version();
    """)

    # Fetch query result
    result = cursor.fetchone()

    print("Database Name:", result[0])
    print("PostgreSQL Version:", result[1])

    # Close cursor and connection
    cursor.close()
    connection.close()

    print("Database connection closed.")

except Exception as error:
    print("Database connection failed!")
    print("Error:", error)
