"""Guardrails: real assignment recovers ~+5; post-hoc labels recover ~0."""

from __future__ import annotations

import math
import random
import statistics as st
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "educational_intervention.csv"


def test_real_assignment_recovers_effect() -> None:
    data = pd.read_csv(DATA)
    treated = data.loc[data["Treatment"] == 1, "Post_Test_Score"]
    control = data.loc[data["Treatment"] == 0, "Post_Test_Score"]
    ate = treated.mean() - control.mean()
    se = math.sqrt(treated.var(ddof=1) / len(treated) + control.var(ddof=1) / len(control))
    assert abs(ate - 5.0) < 2 * se
    assert 4.0 < ate < 5.5


def test_post_hoc_relabel_centers_on_zero() -> None:
    data = pd.read_csv(DATA)
    y = data["Post_Test_Score"].tolist()
    random.seed(0)
    draws = []
    for _ in range(200):
        labels = [1 if random.random() < 0.5 else 0 for _ in y]
        t = [yi for yi, d in zip(y, labels) if d]
        c = [yi for yi, d in zip(y, labels) if not d]
        draws.append(st.mean(t) - st.mean(c))
    assert abs(st.mean(draws)) < 0.25
