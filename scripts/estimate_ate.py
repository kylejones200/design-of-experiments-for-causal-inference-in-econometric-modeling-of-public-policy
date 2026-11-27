#!/usr/bin/env python3
"""Estimate ATE from educational_intervention.csv using the real Treatment column."""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency, ttest_ind

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATA = ROOT / "data" / "educational_intervention.csv"


def smd(a: pd.Series, b: pd.Series) -> float:
    pooled = np.sqrt((a.var(ddof=1) + b.var(ddof=1)) / 2)
    return float((a.mean() - b.mean()) / pooled) if pooled else 0.0


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA)
    args = parser.parse_args()

    data = pd.read_csv(args.data)
    if "Treatment" not in data.columns:
        raise SystemExit(
            "Expected a Treatment column assigned before outcomes were measured."
        )

    treated = data[data["Treatment"] == 1]
    control = data[data["Treatment"] == 0]

    print(f"n={len(data)} treated={len(treated)} control={len(control)}")
    print("\nBalance (continuous: SMD + Welch t; Gender: chi-square)")
    for covariate in ["Age", "Income", "Pre_Test_Score"]:
        t_stat, p_value = ttest_ind(
            treated[covariate], control[covariate], equal_var=False
        )
        print(
            f"  {covariate}: SMD={smd(treated[covariate], control[covariate]):+.3f} "
            f"p={p_value:.3f}"
        )

    table = pd.crosstab(data["Treatment"], data["Gender"])
    _, p_gender, _, _ = chi2_contingency(table)
    print(f"  Gender chi-square p={p_gender:.3f}")
    print(table.to_string())

    ate = treated["Post_Test_Score"].mean() - control["Post_Test_Score"].mean()
    t_stat, p_value = ttest_ind(
        treated["Post_Test_Score"], control["Post_Test_Score"], equal_var=False
    )
    se = np.sqrt(
        treated["Post_Test_Score"].var(ddof=1) / len(treated)
        + control["Post_Test_Score"].var(ddof=1) / len(control)
    )
    lo, hi = ate - 1.96 * se, ate + 1.96 * se
    print(f"\nEstimated ATE: {ate:+.3f}")
    print(f"95% CI: {lo:+.3f} to {hi:+.3f}")
    print(f"Welch t={t_stat:.3f} p={p_value:.3g}")


if __name__ == "__main__":
    main()
