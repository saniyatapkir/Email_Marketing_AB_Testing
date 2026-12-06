import mysql.connector
import os
from pathlib import Path
from dotenv import load_dotenv

# Find the project folder and load the .env file
PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")

connection = None
cursor = None

try:
    # Connect to MySQL database
    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT")),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

    print("MySQL connection established successfully!")

    cursor = connection.cursor()

    # Query 1: Check total customer records
    query = """
    SELECT COUNT(*)
    FROM hillstrom_customers;
    """

    cursor.execute(query)
    result = cursor.fetchone()

    print("\nTotal customer records:", result[0])

    # Query 2: Count customers in each experiment group
    query = """
    SELECT
        segment,
        COUNT(*) AS total_customers
    FROM hillstrom_customers
    GROUP BY segment
    ORDER BY segment;
    """

    cursor.execute(query)
    records = cursor.fetchall()

    print("\nEXPERIMENT GROUP SUMMARY")
    print("-" * 45)
    print(f"{'Experiment Group':<25} {'Customers':>12}")
    print("-" * 45)

    for row in records:
        print(f"{row[0]:<25} {row[1]:>12}")

except mysql.connector.Error as error:
    print("\nMySQL Error:", error)

except Exception as error:
    print("\nError:", error)

finally:
    if cursor is not None:
        cursor.close()

    if connection is not None and connection.is_connected():
        connection.close()
        print("\nMySQL connection closed.")