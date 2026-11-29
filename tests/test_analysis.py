"""Tests for balance checks, the ATE, and post-hoc re-labeling."""

from dataclasses import replace

import numpy as np
import pandas as pd
import pytest

from doe_policy.analysis import (
    check_balance,
    compute_share_smd,
    compute_smd,
    estimate_ate,
    simulate_post_hoc_relabels,
)
from doe_policy.config import AnalysisConfig, DataConfig
from doe_policy.data import generate_student_rows


@pytest.fixture(scope="module")
def students() -> pd.DataFrame:
    # Large sample from the generator so estimates sit close to the built-in truth.
    return pd.DataFrame(generate_student_rows(replace(DataConfig(), n_students=20_000)))


def test_compute_smd_matches_hand_calculation():
    treated = pd.Series([2.0, 4.0, 6.0])  # mean 4, var 4
    control = pd.Series([1.0, 2.0, 3.0])  # mean 2, var 1
    assert compute_smd(treated, control) == pytest.approx(2 / np.sqrt(2.5))


def test_compute_share_smd_is_zero_for_equal_shares():
    assert compute_share_smd(0.4, 0.4) == 0.0


def test_estimate_ate_recovers_true_effect(students):
    estimate = estimate_ate(students, AnalysisConfig())
    assert estimate.ci_low_points < DataConfig().true_effect_points < estimate.ci_high_points
    assert estimate.p_value < AnalysisConfig().significance_level


def test_estimate_ate_finds_nothing_without_effect():
    data = pd.DataFrame(generate_student_rows(replace(DataConfig(), true_effect_points=0.0)))
    estimate = estimate_ate(data, AnalysisConfig())
    assert estimate.ci_low_points < 0 < estimate.ci_high_points


def test_check_balance_covers_every_covariate(students):
    rows = check_balance(students)
    assert [row.test for row in rows] == ["Welch", "Welch", "Welch", "chi-square"]
    assert all(abs(row.smd) < 0.1 for row in rows)  # randomized groups are balanced


def test_post_hoc_relabels_center_on_zero(students):
    config = replace(AnalysisConfig(), n_relabels=200)
    relabels = simulate_post_hoc_relabels(students, config)
    assert relabels.effects_points.shape == (200,)
    assert abs(relabels.mean_effect_points) < 0.1
    # Under the null about 5% of draws look significant; allow sampling noise.
    assert relabels.share_significant < 0.15


def test_post_hoc_relabels_are_seeded(students):
    config = replace(AnalysisConfig(), n_relabels=20)
    first = simulate_post_hoc_relabels(students, config).effects_points
    second = simulate_post_hoc_relabels(students, config).effects_points
    np.testing.assert_array_equal(first, second)
