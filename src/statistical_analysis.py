
"""Statistical testing for the Hillstrom email experiment."""

import pandas as pd
import numpy as np
from pathlib import Path
from scipy import stats


def proportion_test(treatment, control):
    """Compare two independent proportions."""

    n1 = len(treatment)
    n0 = len(control)

    p1 = treatment.mean()
    p0 = control.mean()

    pooled = (treatment.sum() + control.sum()) / (n1 + n0)

    standard_error = np.sqrt(
        pooled * (1 - pooled) * (1 / n1 + 1 / n0)
    )

    z_score = (p1 - p0) / standard_error

    p_value = 2 * stats.norm.sf(abs(z_score))

    # Confidence interval for the difference in proportions
    ci_se = np.sqrt(
        p1 * (1 - p1) / n1 +
        p0 * (1 - p0) / n0
    )

    difference = p1 - p0

    lower = difference - 1.96 * ci_se
    upper = difference + 1.96 * ci_se

    return difference, lower, upper, z_score, p_value


def revenue_test(treatment, control):
    """Compare average revenue using Welch's t-test."""

    treatment_mean = treatment.mean()
    control_mean = control.mean()

    difference = treatment_mean - control_mean

    test = stats.ttest_ind(
        treatment,
        control,
        equal_var=False
    )

    # Welch confidence interval
    treatment_var = treatment.var(ddof=1)
    control_var = control.var(ddof=1)

    standard_error = np.sqrt(
        treatment_var / len(treatment) +
        control_var / len(control)
    )

    df_num = (
        treatment_var / len(treatment) +
        control_var / len(control)
    ) ** 2

    df_den = (
        (treatment_var / len(treatment)) ** 2
        / (len(treatment) - 1)
        +
        (control_var / len(control)) ** 2
        / (len(control) - 1)
    )

    degrees_of_freedom = df_num / df_den

    critical_value = stats.t.ppf(
        0.975,
        degrees_of_freedom
    )

    lower = difference - critical_value * standard_error
    upper = difference + critical_value * standard_error

    return (
        difference,
        lower,
        upper,
        test.statistic,
        test.pvalue
    )


def holm_correction(p_values):
    """Apply Holm-Bonferroni multiple-testing correction."""

    p_values = np.asarray(p_values, dtype=float)

    total = len(p_values)
    order = np.argsort(p_values)

    adjusted = np.empty(total)
    running_max = 0

    for rank, index in enumerate(order):
        corrected = (total - rank) * p_values[index]
        running_max = max(running_max, corrected)
        adjusted[index] = min(running_max, 1.0)

    return adjusted


def main():

    project_folder = Path(__file__).resolve().parents[1]

    input_file = (
        project_folder / "data" / "processed" / "hillstrom_cleaned.csv"
    )

    reports_folder = project_folder / "reports"
    reports_folder.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(input_file)

    print("=" * 65)
    print("HILLSTROM EXPERIMENT: STATISTICAL ANALYSIS")
    print("=" * 65)

    control = df[df["segment"] == "No E-Mail"]

    campaign_groups = ["Mens E-Mail", "Womens E-Mail"]

    results = []

    for campaign in campaign_groups:

        treatment = df[df["segment"] == campaign]

        print(f"\nComparing {campaign} against No E-Mail")

        # Visit rate test
        visit = proportion_test(
            treatment["visit"],
            control["visit"]
        )

        results.append({
            "campaign": campaign,
            "metric": "Visit Rate",
            "treatment_value": treatment["visit"].mean(),
            "control_value": control["visit"].mean(),
            "difference": visit[0],
            "ci_lower": visit[1],
            "ci_upper": visit[2],
            "test_statistic": visit[3],
            "p_value": visit[4]
        })

        # Conversion rate test
        conversion = proportion_test(
            treatment["conversion"],
            control["conversion"]
        )

        results.append({
            "campaign": campaign,
            "metric": "Conversion Rate",
            "treatment_value": treatment["conversion"].mean(),
            "control_value": control["conversion"].mean(),
            "difference": conversion[0],
            "ci_lower": conversion[1],
            "ci_upper": conversion[2],
            "test_statistic": conversion[3],
            "p_value": conversion[4]
        })

        # Revenue per customer test
        revenue = revenue_test(
            treatment["spend"],
            control["spend"]
        )

        results.append({
            "campaign": campaign,
            "metric": "Revenue Per Customer",
            "treatment_value": treatment["spend"].mean(),
            "control_value": control["spend"].mean(),
            "difference": revenue[0],
            "ci_lower": revenue[1],
            "ci_upper": revenue[2],
            "test_statistic": revenue[3],
            "p_value": revenue[4]
        })

    results_df = pd.DataFrame(results)

    # Correct all six primary comparisons
    results_df["holm_adjusted_p_value"] = holm_correction(
        results_df["p_value"]
    )

    results_df["statistically_significant"] = (
        results_df["holm_adjusted_p_value"] < 0.05
    )

    results_df["treatment_value"] *= 100
    results_df["control_value"] *= 100

    # Keep revenue values in their original units.
    for index, row in results_df.iterrows():
        if row["metric"] == "Revenue Per Customer":
            results_df.loc[
                index, ["treatment_value", "control_value"]
            ] /= 100

    results_df["difference"] = results_df.apply(
        lambda row: row["difference"] * 100
        if row["metric"] != "Revenue Per Customer"
        else row["difference"],
        axis=1
    )

    results_df["ci_lower"] = results_df.apply(
        lambda row: row["ci_lower"] * 100
        if row["metric"] != "Revenue Per Customer"
        else row["ci_lower"],
        axis=1
    )

    results_df["ci_upper"] = results_df.apply(
        lambda row: row["ci_upper"] * 100
        if row["metric"] != "Revenue Per Customer"
        else row["ci_upper"],
        axis=1
    )

    results_df.to_csv(
        reports_folder / "statistical_test_results.csv",
        index=False
    )

    print("\nSTATISTICAL TEST RESULTS")
    print(
        results_df[
            [
                "campaign",
                "metric",
                "difference",
                "ci_lower",
                "ci_upper",
                "p_value",
                "holm_adjusted_p_value",
                "statistically_significant"
            ]
        ].round(5).to_string(index=False)
    )

    print("\nINTERPRETATION")

    for _, row in results_df.iterrows():

        status = (
            "Statistically significant"
            if row["statistically_significant"]
            else "Not statistically significant"
        )

        print(
            f"{row['campaign']} | {row['metric']}: {status}"
        )

    print("\nSaved: reports/statistical_test_results.csv")

    print("\n" + "=" * 65)
    print("STATISTICAL ANALYSIS COMPLETED")
    print("=" * 65)


if __name__ == "__main__":
    main()
