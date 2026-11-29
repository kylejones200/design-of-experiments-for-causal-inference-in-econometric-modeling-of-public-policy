"""Balance checks, the average treatment effect, and post-hoc re-labeling."""

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency, norm, ttest_ind

from doe_policy.config import (
    CONTINUOUS_COVARIATES,
    GENDER,
    MALE,
    POST_TEST,
    TREATMENT,
    AnalysisConfig,
)


@dataclass(frozen=True)
class BalanceRow:
    """Balance of one covariate between treatment and control.

    Attributes:
        covariate: Covariate name (``Gender (share M)`` for the categorical one).
        smd: Standardized mean difference, treated minus control, in pooled SDs.
        p_value: Welch t-test p-value (continuous) or chi-square p-value (gender).
        test: Name of the test behind ``p_value``.
    """

    covariate: str
    smd: float
    p_value: float
    test: str


@dataclass(frozen=True)
class EffectEstimate:
    """Difference-in-means estimate of the average treatment effect.

    Attributes:
        ate_points: Treated minus control mean post-test, in points.
        ci_low_points: Lower bound of the normal-approximation interval, in points.
        ci_high_points: Upper bound of the normal-approximation interval, in points.
        t_stat: Welch t statistic.
        p_value: Welch two-sided p-value.
    """

    ate_points: float
    ci_low_points: float
    ci_high_points: float
    t_stat: float
    p_value: float


@dataclass(frozen=True)
class RelabelSummary:
    """Effects estimated after drawing random labels on outcomes that already exist.

    Attributes:
        effects_points: One difference in means per re-labeling, in points.
        p_values: One Welch p-value per re-labeling.
        significance_level: Size used to count significant re-labelings.
    """

    effects_points: np.ndarray
    p_values: np.ndarray
    significance_level: float

    @property
    def mean_effect_points(self) -> float:
        """Mean of the re-labeled effects, in points."""
        return float(self.effects_points.mean())

    @property
    def share_significant(self) -> float:
        """Share of re-labelings whose p-value is below the significance level."""
        return float((self.p_values < self.significance_level).mean())


def split_by_treatment(data: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Split students by the treatment column that generated the outcomes.

    Args:
        data: One row per student.

    Returns:
        Treated rows and control rows.
    """
    return data[data[TREATMENT] == 1], data[data[TREATMENT] == 0]


def compute_smd(treated: pd.Series, control: pd.Series) -> float:
    """Standardized mean difference with the pooled standard deviation (ddof=1).

    Args:
        treated: Covariate values in the treatment group.
        control: Covariate values in the control group.

    Returns:
        (mean treated - mean control) / sqrt((var treated + var control) / 2).
    """
    pooled_sd = np.sqrt((treated.var() + control.var()) / 2)
    return float((treated.mean() - control.mean()) / pooled_sd)


def compute_share_smd(share_treated: float, share_control: float) -> float:
    """Standardized difference of two proportions.

    Args:
        share_treated: Proportion in the treatment group.
        share_control: Proportion in the control group.

    Returns:
        Difference in proportions over the pooled Bernoulli standard deviation.
    """
    pooled_var = (share_treated * (1 - share_treated) + share_control * (1 - share_control)) / 2
    return float((share_treated - share_control) / np.sqrt(pooled_var))


def check_balance(data: pd.DataFrame) -> list[BalanceRow]:
    """Balance tests matched to variable type: SMD + Welch t, and chi-square for gender.

    Args:
        data: One row per student.

    Returns:
        One row per continuous covariate, then gender.
    """
    treated, control = split_by_treatment(data)
    rows = []
    for covariate in CONTINUOUS_COVARIATES:
        p_value = ttest_ind(treated[covariate], control[covariate], equal_var=False).pvalue
        rows.append(
            BalanceRow(
                covariate=covariate,
                smd=compute_smd(treated[covariate], control[covariate]),
                p_value=float(p_value),
                test="Welch",
            )
        )
    table = pd.crosstab(data[GENDER], data[TREATMENT])
    gender_p = chi2_contingency(table).pvalue
    gender_smd = compute_share_smd(
        float((treated[GENDER] == MALE).mean()), float((control[GENDER] == MALE).mean())
    )
    rows.append(
        BalanceRow(
            covariate=f"{GENDER} (share {MALE})",
            smd=gender_smd,
            p_value=float(gender_p),
            test="chi-square",
        )
    )
    return rows


def estimate_ate(data: pd.DataFrame, config: AnalysisConfig) -> EffectEstimate:
    """Difference in mean post-test scores with a normal interval and Welch t-test.

    Args:
        data: One row per student.
        config: Confidence level for the interval.

    Returns:
        The estimate.
    """
    treated, control = split_by_treatment(data)
    y_treated, y_control = treated[POST_TEST], control[POST_TEST]
    ate = float(y_treated.mean() - y_control.mean())
    standard_error = float(
        np.sqrt(y_treated.var() / len(y_treated) + y_control.var() / len(y_control))
    )
    z_critical = float(norm.ppf(1 - (1 - config.confidence_level) / 2))
    welch = ttest_ind(y_treated, y_control, equal_var=False)
    return EffectEstimate(
        ate_points=ate,
        ci_low_points=ate - z_critical * standard_error,
        ci_high_points=ate + z_critical * standard_error,
        t_stat=float(welch.statistic),
        p_value=float(welch.pvalue),
    )


def simulate_post_hoc_relabels(data: pd.DataFrame, config: AnalysisConfig) -> RelabelSummary:
    """Draw fresh Binomial treatment labels after the outcomes exist and compare means.

    This is the mistake the article warns against: labels drawn after the post-test are
    unrelated to who received the program, so the "effects" center on zero.

    Args:
        data: One row per student.
        config: Number of draws, seed, label probability, and significance level.

    Returns:
        Effects and p-values of every re-labeling.
    """
    rng = np.random.default_rng(config.relabel_seed)
    outcome = data[POST_TEST].to_numpy()
    effects = np.empty(config.n_relabels)
    p_values = np.empty(config.n_relabels)
    for draw in range(config.n_relabels):
        labels = rng.binomial(1, config.relabel_probability, size=outcome.size).astype(bool)
        effects[draw] = outcome[labels].mean() - outcome[~labels].mean()
        p_values[draw] = ttest_ind(outcome[labels], outcome[~labels], equal_var=False).pvalue
    return RelabelSummary(
        effects_points=effects,
        p_values=p_values,
        significance_level=config.significance_level,
    )
