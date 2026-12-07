import mysql.connector
import os
import pandas as pd
from pathlib import Path
from dotenv import load_dotenv

# Project folders
PROJECT_ROOT = Path(__file__).resolve().parents[1]
REPORTS_FOLDER = PROJECT_ROOT / "reports"

# Load database settings
load_dotenv(PROJECT_ROOT / ".env")

connection = None
cursor = None


def run_query(query):
    """Execute a SQL query and return the results as a DataFrame."""

    cursor.execute(query)
    records = cursor.fetchall()
    columns = [column[0] for column in cursor.description]

    return pd.DataFrame(records, columns=columns)


try:
    # Connect to MySQL
    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT")),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

    cursor = connection.cursor()

    print("MySQL connection established successfully!")

    # Create reports folder if it does not exist
    REPORTS_FOLDER.mkdir(parents=True, exist_ok=True)

    query_file = PROJECT_ROOT / "sql" / "analysis_queries.sql"
    group_query, lift_query, segment_query = [
        query.strip()
        for query in query_file.read_text(encoding="utf-8").split(";")
        if query.strip()
    ]

    # QUERY 1: Experiment group performance

    group_summary = run_query(group_query)

    group_summary.to_csv(
        REPORTS_FOLDER / "sql_experiment_summary.csv",
        index=False
    )

    print("\n1. EXPERIMENT GROUP PERFORMANCE")
    print(group_summary.to_string(index=False))

    # QUERY 2: Campaign performance compared with control group

    lift_summary = run_query(lift_query)

    lift_summary.to_csv(
        REPORTS_FOLDER / "sql_campaign_lift.csv",
        index=False
    )

    print("\n2. CAMPAIGN LIFT COMPARED WITH CONTROL")
    print(lift_summary.to_string(index=False))

    # QUERY 3: Customer segment analysis

    customer_analysis = run_query(segment_query)

    customer_analysis.to_csv(
        REPORTS_FOLDER / "sql_customer_segment_analysis.csv",
        index=False
    )

    print("\n3. CUSTOMER SEGMENT ANALYSIS")
    print(customer_analysis.to_string(index=False))

    print("\n" + "=" * 55)
    print("SQL ANALYSIS COMPLETED SUCCESSFULLY!")
    print("Three CSV reports saved in the reports folder.")
    print("=" * 55)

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