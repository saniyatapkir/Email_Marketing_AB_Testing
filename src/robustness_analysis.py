
"""Robustness analysis for the Hillstrom email experiment."""

import pandas as pd
import numpy as np
from pathlib import Path
from scipy import stats


def bootstrap_mean_difference(
    treatment,
    control,
    iterations=10000,
    seed=42
):
    """Bootstrap the difference in average revenue per customer."""

    rng = np.random.default_rng(seed)

    treatment = np.asarray(treatment)
    control = np.asarray(control)

    differences = np.empty(iterations)

    for i in range(iterations):

        treatment_sample = rng.choice(
            treatment,
            size=len(treatment),
            replace=True
        )

        control_sample = rng.choice(
            control,
            size=len(control),
            replace=True
        )

        differences[i] = (
            treatment_sample.mean() - control_sample.mean()
        )

    lower, upper = np.percentile(
        differences,
        [2.5, 97.5]
    )

    observed_difference = treatment.mean() - control.mean()

    # Two-sided bootstrap p-value using the null distribution
    centered = differences - observed_difference

    p_value = min(
        1.0,
        2 * min(
            np.mean(centered <= -abs(observed_difference)),
            np.mean(centered >= abs(observed_difference))
        )
    )

    return observed_difference, lower, upper, p_value


def welch_test(treatment, control):

    result = stats.ttest_ind(
        treatment,
        control,
        equal_var=False
    )

    return result.statistic, result.pvalue


def main():

    project_folder = Path(__file__).resolve().parents[1]

    input_file = (
        project_folder
        / "data"
        / "processed"
        / "hillstrom_cleaned.csv"
    )

    reports_folder = project_folder / "reports"
    reports_folder.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(input_file)

    print("=" * 65)
    print("HILLSTROM EXPERIMENT: ROBUSTNESS ANALYSIS")
    print("=" * 65)

    # --------------------------------------------------
    # 1. DIRECT CAMPAIGN COMPARISON
    # --------------------------------------------------

    print("\n1. MEN'S EMAIL VS WOMEN'S EMAIL")

    men = df[df["segment"] == "Mens E-Mail"]
    women = df[df["segment"] == "Womens E-Mail"]

    direct_results = []

    metrics = [
        ("Visit Rate", "visit"),
        ("Conversion Rate", "conversion"),
        ("Revenue Per Customer", "spend")
    ]

    for metric_name, column in metrics:

        if column in ["visit", "conversion"]:

            difference = (
                men[column].mean() - women[column].mean()
            )

            test = stats.test = stats.ttest_ind(
                men[column],
                women[column],
                equal_var=False
            )

            # Difference in proportions confidence interval
            p1 = men[column].mean()
            p2 = women[column].mean()

            se = np.sqrt(
                p1 * (1 - p1) / len(men)
                + p2 * (1 - p2) / len(women)
            )

            lower = difference - 1.96 * se
            upper = difference + 1.96 * se

            # Use a two-proportion z-test for binary outcomes
            pooled = (
                men[column].sum() + women[column].sum()
            ) / (len(men) + len(women))

            z = difference / np.sqrt(
                pooled * (1 - pooled)
                * (1 / len(men) + 1 / len(women))
            )

            p_value = 2 * stats.norm.sf(abs(z))

        else:

            difference, lower, upper, p_value = (
                bootstrap_mean_difference(
                    men[column],
                    women[column],
                    iterations=10000,
                    seed=42
                )
            )

        direct_results.append({
            "metric": metric_name,
            "mens_value": men[column].mean(),
            "womens_value": women[column].mean(),
            "difference_mens_minus_womens": difference,
            "ci_lower": lower,
            "ci_upper": upper,
            "p_value": p_value
        })

    direct_df = pd.DataFrame(direct_results)

    print(direct_df.round(6).to_string(index=False))

    # --------------------------------------------------
    # 2. BOOTSTRAP REVENUE COMPARISON AGAINST CONTROL
    # --------------------------------------------------

    print("\n2. BOOTSTRAP REVENUE ANALYSIS")

    control = df[df["segment"] == "No E-Mail"]

    bootstrap_results = []

    for campaign_name, treatment in [
        ("Mens E-Mail", men),
        ("Womens E-Mail", women)
    ]:

        difference, lower, upper, p_value = (
            bootstrap_mean_difference(
                treatment["spend"],
                control["spend"],
                iterations=10000,
                seed=42
            )
        )

        bootstrap_results.append({
            "campaign": campaign_name,
            "revenue_lift_per_customer": difference,
            "ci_lower": lower,
            "ci_upper": upper,
            "bootstrap_p_value": p_value
        })

    bootstrap_df = pd.DataFrame(bootstrap_results)

    print(bootstrap_df.round(6).to_string(index=False))

    # --------------------------------------------------
    # 3. SAVE RESULTS
    # --------------------------------------------------

    direct_df.to_csv(
        reports_folder / "direct_campaign_comparison.csv",
        index=False
    )

    bootstrap_df.to_csv(
        reports_folder / "bootstrap_revenue_results.csv",
        index=False
    )

    print("\nSaved files:")
    print("- reports/direct_campaign_comparison.csv")
    print("- reports/bootstrap_revenue_results.csv")

    print("\n" + "=" * 65)
    print("ROBUSTNESS ANALYSIS COMPLETED")
    print("=" * 65)


if __name__ == "__main__":
    main()
