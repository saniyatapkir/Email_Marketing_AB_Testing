"""Clean and prepare the Hillstrom dataset."""

import pandas as pd
from pathlib import Path


def main():
    # Set project paths
    project_folder = Path(__file__).resolve().parents[1]

    input_file = project_folder / "data" / "raw" / "hillstrom.csv"
    output_file = project_folder / "data" / "processed" / "hillstrom_cleaned.csv"

    # Load original dataset
    df = pd.read_csv(input_file)

    original_rows = len(df)

    print("=" * 50)
    print("HILLSTROM DATA CLEANING")
    print("=" * 50)

    # Standardize column names
    df.columns = df.columns.str.strip().str.lower()

    # Remove accidental spaces from text values
    for column in df.columns:
        if pd.api.types.is_string_dtype(df[column]):
            df[column] = df[column].str.strip()

    # Validate experiment groups without deleting records
    valid_groups = ["Mens E-Mail", "Womens E-Mail", "No E-Mail"]

    if not df["segment"].isin(valid_groups).all():
        raise ValueError("Unexpected experiment group found.")

    # Validate binary columns
    binary_columns = ["mens", "womens", "newbie", "visit", "conversion"]

    for column in binary_columns:
        if not df[column].isin([0, 1]).all():
            raise ValueError(f"Invalid values found in {column}")

    # Validate spending
    if (df["spend"] < 0).any():
        raise ValueError("Negative spending values found.")

    # Validate outcome consistency
    if ((df["conversion"] == 1) & (df["visit"] == 0)).any():
        raise ValueError("Conversion without visit detected.")

    if ((df["spend"] > 0) & (df["conversion"] == 0)).any():
        raise ValueError("Spending without conversion detected.")

    # Save cleaned dataset
    output_file.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_file, index=False)

    print("\nCleaning completed successfully.")
    print("Original records:", original_rows)
    print("Cleaned records:", len(df))
    print("Columns:", len(df.columns))
    print("Missing values:", df.isnull().sum().sum())
    print("Duplicate rows retained:", df.duplicated().sum())
    print("Saved file:", output_file)

    print("\nExperiment group counts:")
    print(df["segment"].value_counts())


if __name__ == "__main__":
    main()