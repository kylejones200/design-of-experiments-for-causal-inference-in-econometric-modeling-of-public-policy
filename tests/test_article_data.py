"""Tests for the article data command: the post's code runs on the file it writes."""

import contextlib
import io
import re
from pathlib import Path

import pytest

from doe_policy import article_data
from doe_policy.analysis import estimate_ate
from doe_policy.config import DATA_PATH, AnalysisConfig
from doe_policy.data import load_students

ARTICLE = Path(__file__).resolve().parents[1] / "article.md"


def test_write_article_data_copies_the_bundled_csv(tmp_path: Path) -> None:
    path = article_data.write_article_data(tmp_path)
    assert path == tmp_path / "educational_intervention.csv"
    assert path.read_bytes() == DATA_PATH.read_bytes()


def test_article_code_runs_from_the_written_file(tmp_path: Path, monkeypatch) -> None:
    article_data.main(["--dest-dir", str(tmp_path)])
    monkeypatch.chdir(tmp_path)
    blocks = re.findall(r"```python\n(.*?)```", ARTICLE.read_text(encoding="utf-8"), re.S)
    namespace: dict = {}
    with contextlib.redirect_stdout(io.StringIO()):
        for block in blocks:
            exec(block, namespace)  # noqa: S102 - trusted, repo-local article code
    estimate = estimate_ate(load_students(DATA_PATH), AnalysisConfig())
    assert namespace["ATE"] == pytest.approx(estimate.ate_points, rel=1e-12)
