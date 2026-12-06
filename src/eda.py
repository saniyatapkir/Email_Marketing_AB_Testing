
"""Exploratory Data Analysis for the Hillstrom Email Marketing Experiment."""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path


def main():

    # --------------------------------------------------
    # 1. PROJECT PATHS
    # --------------------------------------------------

    project_folder = Path(__file__).resolve().parents[1]

    input_file = (
        project_folder / "data" / "processed" / "hillstrom_cleaned.csv"
    )

    reports_folder = project_folder / "reports"
    reports_folder.mkdir(parents=True, exist_ok=True)

    charts_folder = reports_folder / "charts"
    charts_folder.mkdir(parents=True, exist_ok=True)

    # --------------------------------------------------
    # 2. LOAD DATASET
    # --------------------------------------------------

    df = pd.read_csv(input_file)

    print("=" * 60)
    print("HILLSTROM EMAIL MARKETING EXPERIMENT")
    print("EXPLORATORY DATA ANALYSIS")
    print("=" * 60)

    print("\nDataset shape:", df.shape)

    # --------------------------------------------------
    # 3. EXPERIMENT GROUP DISTRIBUTION
    # --------------------------------------------------

    print("\n1. EXPERIMENT GROUP DISTRIBUTION")

    group_counts = df["segment"].value_counts()

    print(group_counts)

    plt.figure(figsize=(9, 5))
    sns.countplot(
        data=df,
        x="segment",
        order=["No E-Mail", "Mens E-Mail", "Womens E-Mail"]
    )

    plt.title("Customer Distribution Across Experiment Groups")
    plt.xlabel("Experiment Group")
    plt.ylabel("Number of Customers")
    plt.tight_layout()

    plt.savefig(
        charts_folder / "01_experiment_group_distribution.png",
        dpi=300
    )
    plt.close()

    # --------------------------------------------------
    # 4. CUSTOMER BEHAVIOUR BY EXPERIMENT GROUP
    # --------------------------------------------------

    print("\n2. CUSTOMER BEHAVIOUR ANALYSIS")

    summary = df.groupby("segment").agg(
        customers=("segment", "size"),
        visits=("visit", "sum"),
        conversions=("conversion", "sum"),
        total_revenue=("spend", "sum"),
        average_revenue_per_customer=("spend", "mean"),
        average_spend_per_converter=(
            "spend",
            lambda x: x[df.loc[x.index, "conversion"] == 1].mean()
        )
    ).reset_index()

    summary["visit_rate"] = (
        summary["visits"] / summary["customers"] * 100
    )

    summary["conversion_rate"] = (
        summary["conversions"] / summary["customers"] * 100
    )

    summary["average_revenue_per_customer"] = (
        summary["average_revenue_per_customer"].round(2)
    )

    summary["average_spend_per_converter"] = (
        summary["average_spend_per_converter"].round(2)
    )

    summary["visit_rate"] = summary["visit_rate"].round(2)
    summary["conversion_rate"] = summary["conversion_rate"].round(2)

    summary["total_revenue"] = summary["total_revenue"].round(2)

    summary = summary.set_index("segment").reindex(
        ["No E-Mail", "Mens E-Mail", "Womens E-Mail"]
    ).reset_index()

    print("\nCUSTOMER BEHAVIOUR SUMMARY")
    print(summary.to_string(index=False))

    summary.to_csv(
        reports_folder / "experiment_group_summary.csv",
        index=False
    )

    # --------------------------------------------------
    # 5. VISIT RATE COMPARISON
    # --------------------------------------------------

    print("\n3. VISIT RATE COMPARISON")

    plt.figure(figsize=(9, 5))

    sns.barplot(
        data=summary,
        x="segment",
        y="visit_rate"
    )

    plt.title("Visit Rate by Experiment Group")
    plt.xlabel("Experiment Group")
    plt.ylabel("Visit Rate (%)")
    plt.tight_layout()

    plt.savefig(
        charts_folder / "02_visit_rate_comparison.png",
        dpi=300
    )
    plt.close()

    # --------------------------------------------------
    # 6. CONVERSION RATE COMPARISON
    # --------------------------------------------------

    print("\n4. CONVERSION RATE COMPARISON")

    plt.figure(figsize=(9, 5))

    sns.barplot(
        data=summary,
        x="segment",
        y="conversion_rate"
    )

    plt.title("Conversion Rate by Experiment Group")
    plt.xlabel("Experiment Group")
    plt.ylabel("Conversion Rate (%)")
    plt.tight_layout()

    plt.savefig(
        charts_folder / "03_conversion_rate_comparison.png",
        dpi=300
    )
    plt.close()

    # --------------------------------------------------
    # 7. REVENUE PER CUSTOMER COMPARISON
    # --------------------------------------------------

    print("\n5. REVENUE PER CUSTOMER COMPARISON")

    plt.figure(figsize=(9, 5))

    sns.barplot(
        data=summary,
        x="segment",
        y="average_revenue_per_customer"
    )

    plt.title("Average Revenue per Customer")
    plt.xlabel("Experiment Group")
    plt.ylabel("Revenue per Customer")
    plt.tight_layout()

    plt.savefig(
        charts_folder / "04_revenue_per_customer.png",
        dpi=300
    )
    plt.close()

    # --------------------------------------------------
    # 8. CAMPAIGN LIFT AGAINST CONTROL
    # --------------------------------------------------

    print("\n6. CAMPAIGN LIFT AGAINST CONTROL")

    control = summary[
        summary["segment"] == "No E-Mail"
    ].iloc[0]

    campaign_results = []

    for group in ["Mens E-Mail", "Womens E-Mail"]:

        treatment = summary[
            summary["segment"] == group
        ].iloc[0]

        visit_lift = (
            treatment["visit_rate"] - control["visit_rate"]
        )

        conversion_lift = (
            treatment["conversion_rate"] - control["conversion_rate"]
        )

        revenue_lift = (
            treatment["average_revenue_per_customer"]
            - control["average_revenue_per_customer"]
        )

        campaign_results.append({
            "campaign": group,
            "visit_lift_percentage_points": round(visit_lift, 4),
            "conversion_lift_percentage_points": round(
                conversion_lift, 4
            ),
            "revenue_lift_per_customer": round(revenue_lift, 4)
        })

    lift_df = pd.DataFrame(campaign_results)

    print(lift_df.to_string(index=False))

    lift_df.to_csv(
        reports_folder / "campaign_lift_summary.csv",
        index=False
    )

    # --------------------------------------------------
    # 9. REVENUE DISTRIBUTION
    # --------------------------------------------------

    print("\n7. REVENUE DISTRIBUTION")

    plt.figure(figsize=(10, 5))

    sns.boxplot(
        data=df,
        x="segment",
        y="spend",
        order=["No E-Mail", "Mens E-Mail", "Womens E-Mail"]
    )

    plt.title("Customer Spending Distribution by Experiment Group")
    plt.xlabel("Experiment Group")
    plt.ylabel("Customer Spending")
    plt.tight_layout()

    plt.savefig(
        charts_folder / "05_spending_distribution.png",
        dpi=300
    )
    plt.close()

    # --------------------------------------------------
    # 10. CUSTOMER SEGMENT ANALYSIS
    # --------------------------------------------------

    print("\n8. CUSTOMER SEGMENT ANALYSIS")

    segment_analysis = df.groupby(
        ["segment", "newbie"]
    ).agg(
        customers=("newbie", "size"),
        conversions=("conversion", "sum"),
        revenue=("spend", "sum")
    ).reset_index()

    segment_analysis["conversion_rate"] = (
        segment_analysis["conversions"]
        / segment_analysis["customers"] * 100
    ).round(2)

    segment_analysis["revenue_per_customer"] = (
        segment_analysis["revenue"]
        / segment_analysis["customers"]
    ).round(2)

    print(segment_analysis.to_string(index=False))

    segment_analysis.to_csv(
        reports_folder / "customer_segment_analysis.csv",
        index=False
    )

    # --------------------------------------------------
    # 11. FINAL REPORT
    # --------------------------------------------------

    print("\n" + "=" * 60)
    print("EDA COMPLETED SUCCESSFULLY")
    print("=" * 60)

    print("\nGenerated files:")
    print("- reports/experiment_group_summary.csv")
    print("- reports/campaign_lift_summary.csv")
    print("- reports/customer_segment_analysis.csv")
    print("- reports/charts/")

    print("\nAll charts saved successfully.")


if __name__ == "__main__":
    main()
