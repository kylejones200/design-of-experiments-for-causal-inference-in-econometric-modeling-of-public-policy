"""Seeded generator and loader for the synthetic educational-intervention dataset."""

import csv
import random
from pathlib import Path

import pandas as pd

from doe_policy.config import (
    AGE,
    COLUMNS,
    FEMALE,
    GENDER,
    INCOME,
    MALE,
    POST_TEST,
    PRE_TEST,
    STUDENT_ID,
    TREATMENT,
    VALUE_DECIMALS,
    DataConfig,
)


def generate_student_rows(config: DataConfig) -> list[dict[str, object]]:
    """Simulate one student per row; treatment is assigned before the post-test.

    Args:
        config: Generator settings.

    Returns:
        Rows keyed by the dataset's column names, values rounded as stored in the CSV.
    """
    outcome_rng = random.Random(config.seed)
    pre = [
        outcome_rng.gauss(config.pre_test_mean_points, config.pre_test_sd_points)
        for _ in range(config.n_students)
    ]
    treatment = [
        int(outcome_rng.random() < config.treatment_probability) for _ in range(config.n_students)
    ]
    post = [
        config.post_test_slope * score
        + config.post_test_intercept_points
        + config.true_effect_points * assigned
        + outcome_rng.gauss(0, config.post_test_noise_sd_points)
        for score, assigned in zip(pre, treatment, strict=True)
    ]

    demographics_rng = random.Random(config.demographics_seed)
    rows = []
    for index in range(config.n_students):
        is_male = demographics_rng.random() < config.male_probability
        age = demographics_rng.gauss(config.age_mean_years, config.age_sd_years)
        income = demographics_rng.gauss(config.income_mean_dollars, config.income_sd_dollars)
        rows.append(
            {
                STUDENT_ID: index + 1,
                AGE: round(age, VALUE_DECIMALS),
                GENDER: MALE if is_male else FEMALE,
                INCOME: round(max(config.income_floor_dollars, income), VALUE_DECIMALS),
                PRE_TEST: round(pre[index], VALUE_DECIMALS),
                TREATMENT: treatment[index],
                POST_TEST: round(post[index], VALUE_DECIMALS),
            }
        )
    return rows


def write_students_csv(config: DataConfig, path: Path) -> Path:
    """Write the simulated dataset to ``path`` in the bundled CSV's exact format.

    Args:
        config: Generator settings.
        path: Destination CSV; parent folders are created.

    Returns:
        The path written.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(COLUMNS))
        writer.writeheader()
        writer.writerows(generate_student_rows(config))
    return path


def load_students(path: Path) -> pd.DataFrame:
    """Read the dataset and check it has the treatment column assigned before outcomes.

    Args:
        path: CSV with the dataset's columns.

    Returns:
        One row per student.

    Raises:
        ValueError: If any expected column is missing.
    """
    frame = pd.read_csv(path)
    missing = [column for column in COLUMNS if column not in frame.columns]
    if missing:
        raise ValueError(f"{path.name} is missing columns: {', '.join(missing)}")
    return frame
