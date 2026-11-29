"""Run settings and fixed names for the educational-intervention example.

Every default is the value behind the article's numbers, so ``python -m doe_policy``
reproduces the article. Scores are test points, ages are years, incomes are dollars.
"""

from dataclasses import dataclass, field
from pathlib import Path

# Repository layout: this file is src/doe_policy/config.py, so the root is two up.
REPO_ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = REPO_ROOT / "data" / "educational_intervention.csv"  # bundled synthetic dataset
OUTPUT_LOG = REPO_ROOT / "output.log"  # copy of every reported line, rewritten each run
FIGURE_PATH = REPO_ROOT / "figures" / "relabel_vs_assignment.png"

# Column names of educational_intervention.csv.
STUDENT_ID = "Student_ID"
AGE = "Age"  # years
GENDER = "Gender"  # "M" or "F"
INCOME = "Income"  # household income, dollars
PRE_TEST = "Pre_Test_Score"  # points
TREATMENT = "Treatment"  # 1 if assigned to the program before the post-test, else 0
POST_TEST = "Post_Test_Score"  # points
COLUMNS = (STUDENT_ID, AGE, GENDER, INCOME, PRE_TEST, TREATMENT, POST_TEST)
CONTINUOUS_COVARIATES = (AGE, INCOME, PRE_TEST)  # balance-checked with SMD + Welch t
MALE = "M"
FEMALE = "F"
VALUE_DECIMALS = 2  # decimals stored in the CSV


@dataclass(frozen=True)
class DataConfig:
    """Settings of the seeded generator that writes ``educational_intervention.csv``.

    Pre-test, treatment and post-test draw from one ``random.Random`` stream; demographics
    draw from a second stream so they do not shift the outcome draws.

    Attributes:
        seed: Seed of the outcome stream (pre-test, treatment, post-test).
        demographics_seed: Seed of the separate demographics stream.
        n_students: Number of simulated students.
        true_effect_points: Causal effect of the program on the post-test, in points.
        treatment_probability: Probability a student is assigned to the program.
        pre_test_mean_points: Mean pre-test score, in points.
        pre_test_sd_points: Standard deviation of the pre-test score, in points.
        post_test_slope: Post-test points per pre-test point.
        post_test_intercept_points: Post-test score at a pre-test of zero, in points.
        post_test_noise_sd_points: Standard deviation of post-test noise, in points.
        male_probability: Probability a student is recorded as male.
        age_mean_years: Mean age, in years.
        age_sd_years: Standard deviation of age, in years.
        income_mean_dollars: Mean household income, in dollars.
        income_sd_dollars: Standard deviation of household income, in dollars.
        income_floor_dollars: Lowest household income allowed, in dollars.
    """

    seed: int = 42
    demographics_seed: int = 5
    n_students: int = 2000
    true_effect_points: float = 5.0
    treatment_probability: float = 0.5
    pre_test_mean_points: float = 70.0
    pre_test_sd_points: float = 10.0
    post_test_slope: float = 0.6
    post_test_intercept_points: float = 30.0
    post_test_noise_sd_points: float = 8.0
    male_probability: float = 0.5
    age_mean_years: float = 16.0
    age_sd_years: float = 1.2
    income_mean_dollars: float = 55_000.0
    income_sd_dollars: float = 18_000.0
    income_floor_dollars: float = 10_000.0


@dataclass(frozen=True)
class AnalysisConfig:
    """Settings of the estimation and the post-hoc re-labeling simulation.

    Attributes:
        confidence_level: Coverage of the normal-approximation interval for the ATE.
        significance_level: Test size used to count "significant" re-labeled effects.
        n_relabels: Number of post-hoc random re-labelings of the existing outcomes.
        relabel_seed: Seed of ``numpy.random.default_rng`` for the re-labelings.
        relabel_probability: Probability each student gets a post-hoc treatment label.
    """

    confidence_level: float = 0.95
    significance_level: float = 0.05
    n_relabels: int = 1000
    relabel_seed: int = 42
    relabel_probability: float = 0.5


@dataclass(frozen=True)
class RunConfig:
    """All settings of one end-to-end run.

    Attributes:
        data: Generator settings for the synthetic dataset.
        analysis: Estimation and simulation settings.
    """

    data: DataConfig = field(default_factory=DataConfig)
    analysis: AnalysisConfig = field(default_factory=AnalysisConfig)
