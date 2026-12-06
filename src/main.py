
"""Complete data quality assessment for the Hillstrom dataset."""

import pandas as pd
from pathlib import Path


def main():

    # 1. Load dataset
    project_folder = Path(__file__).resolve().parents[1]
    file_path = project_folder / "data" / "raw" / "hillstrom.csv"

    df = pd.read_csv(file_path)

    print("=" * 60)
    print("HILLSTROM DATA QUALITY ASSESSMENT")
    print("=" * 60)

    # 2. Dataset information
    print("\n1. DATASET INFORMATION")
    print("Total records:", len(df))
    print("Total columns:", len(df.columns))
    print("Column names:", df.columns.tolist())

    # 3. Missing values
    print("\n2. MISSING VALUE CHECK")
    print(df.isnull().sum())
    print("Total missing values:", df.isnull().sum().sum())

    # 4. Duplicate investigation
    print("\n3. DUPLICATE INVESTIGATION")
    print("Completely duplicated rows:", df.duplicated().sum())
    print("Rows involved in duplicate groups:",
          df.duplicated(keep=False).sum())

    print("Decision: Duplicates will not be deleted because")
    print("the dataset does not provide a unique customer ID.")

    # 5. Experiment groups
    print("\n4. EXPERIMENT GROUP DISTRIBUTION")
    print(df["segment"].value_counts())

    expected_groups = {
        "Mens E-Mail",
        "Womens E-Mail",
        "No E-Mail"
    }

    actual_groups = set(df["segment"].dropna().unique())

    print("All expected groups present:",
          actual_groups == expected_groups)

    # 6. Binary columns
    print("\n5. BINARY COLUMN VALIDATION")

    binary_columns = [
        "mens", "womens", "newbie", "visit", "conversion"
    ]

    for column in binary_columns:
        values = sorted(df[column].dropna().unique())
        valid = set(values).issubset({0, 1})
        print(f"{column}: {values} | Valid: {valid}")

    # 7. Spending validation
    print("\n6. SPENDING VALIDATION")
    print("Minimum spending:", df["spend"].min())
    print("Maximum spending:", df["spend"].max())
    print("Negative spending:", (df["spend"] < 0).sum())

    # 8. Data type check
    print("\n7. DATA TYPES")
    print(df.dtypes)

    # 9. Experiment assignment consistency
    print("\n8. EXPERIMENT ASSIGNMENT CHECK")

    print("Men's campaign assignment:")
    print((df["segment"] == "Mens E-Mail").sum())

    print("Women's campaign assignment:")
    print((df["segment"] == "Womens E-Mail").sum())

    print("Control group assignment:")
    print((df["segment"] == "No E-Mail").sum())

    # 10. Outcome consistency
    print("\n9. OUTCOME VALIDATION")

    print("Conversions without visits:",
          ((df["conversion"] == 1) & (df["visit"] == 0)).sum())

    print("Spending without conversion:",
          ((df["spend"] > 0) & (df["conversion"] == 0)).sum())

    # 11. Final report
    print("\n" + "=" * 60)
    print("DATA QUALITY ASSESSMENT COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    main()
