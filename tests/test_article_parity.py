"""Parity: the article's published code fences and the package give the same numbers."""

import contextlib
import io
import os
import re
from pathlib import Path

import pytest

from doe_policy.analysis import check_balance, estimate_ate
from doe_policy.config import DATA_PATH, AnalysisConfig
from doe_policy.data import load_students

ARTICLE = Path(__file__).resolve().parents[1] / "article.md"


@pytest.fixture(scope="module")
def article_namespace() -> dict:
    """Execute every python fence of article.md in one namespace, next to the CSV."""
    blocks = re.findall(r"```python\n(.*?)```", ARTICLE.read_text(encoding="utf-8"), re.S)
    namespace: dict = {}
    cwd = Path.cwd()
    os.chdir(DATA_PATH.parent)  # the article reads "educational_intervention.csv"
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            for block in blocks:
                exec(block, namespace)  # noqa: S102 - trusted, repo-local article code
    finally:
        os.chdir(cwd)
    return namespace


def test_article_has_three_code_fences():
    assert len(re.findall(r"```python\n", ARTICLE.read_text(encoding="utf-8"))) == 3


def test_ate_and_t_test_parity(article_namespace):
    estimate = estimate_ate(load_students(DATA_PATH), AnalysisConfig())
    assert estimate.ate_points == pytest.approx(article_namespace["ATE"], rel=1e-12)
    assert estimate.t_stat == pytest.approx(article_namespace["t_stat"], rel=1e-12)
    assert estimate.p_value == pytest.approx(article_namespace["p_value"], rel=1e-9)


def test_gender_balance_parity(article_namespace):
    gender = check_balance(load_students(DATA_PATH))[-1]
    # The balance fence ends on the gender row, so smd and p hold its values.
    assert gender.smd == pytest.approx(article_namespace["smd"], rel=1e-12)
    assert gender.p_value == pytest.approx(article_namespace["p"], rel=1e-12)
