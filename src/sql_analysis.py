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

    # QUERY 1: Experiment group performance
    group_query = """
    SELECT
        segment AS experiment_group,
        COUNT(*) AS total_customers,
        SUM(visit) AS total_visits,
        SUM(conversion) AS total_conversions,
        ROUND(AVG(visit) * 100, 2) AS visit_rate_percent,
        ROUND(AVG(conversion) * 100, 2) AS conversion_rate_percent,
        ROUND(SUM(spend), 2) AS total_revenue,
        ROUND(AVG(spend), 2) AS revenue_per_customer
    FROM hillstrom_customers
    GROUP BY segment
    ORDER BY segment;
    """

    group_summary = run_query(group_query)

    group_summary.to_csv(
        REPORTS_FOLDER / "sql_experiment_summary.csv",
        index=False
    )

    print("\n1. EXPERIMENT GROUP PERFORMANCE")
    print(group_summary.to_string(index=False))

    # QUERY 2: Campaign performance compared with control group
    lift_query = """
    WITH group_metrics AS (
        SELECT
            segment,
            AVG(visit) * 100 AS visit_rate,
            AVG(conversion) * 100 AS conversion_rate,
            AVG(spend) AS revenue_per_customer
        FROM hillstrom_customers
        GROUP BY segment
    ),
    control AS (
        SELECT *
        FROM group_metrics
        WHERE segment = 'No E-Mail'
    )
    SELECT
        campaign.segment AS campaign_group,

        ROUND(campaign.visit_rate - control.visit_rate, 2)
            AS visit_rate_lift_pp,

        ROUND(campaign.conversion_rate - control.conversion_rate, 2)
            AS conversion_rate_lift_pp,

        ROUND(
            campaign.revenue_per_customer
            - control.revenue_per_customer, 2
        ) AS revenue_lift_per_customer

    FROM group_metrics AS campaign
    CROSS JOIN control
    WHERE campaign.segment != 'No E-Mail'
    ORDER BY campaign.segment;
    """

    lift_summary = run_query(lift_query)

    lift_summary.to_csv(
        REPORTS_FOLDER / "sql_campaign_lift.csv",
        index=False
    )

    print("\n2. CAMPAIGN LIFT COMPARED WITH CONTROL")
    print(lift_summary.to_string(index=False))

    # QUERY 3: Customer segment analysis
    segment_query = """
    SELECT
        segment AS experiment_group,
        newbie AS customer_type,
        COUNT(*) AS total_customers,
        ROUND(AVG(visit) * 100, 2) AS visit_rate_percent,
        ROUND(AVG(conversion) * 100, 2) AS conversion_rate_percent,
        ROUND(AVG(spend), 2) AS revenue_per_customer
    FROM hillstrom_customers
    GROUP BY segment, newbie
    ORDER BY segment, newbie;
    """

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