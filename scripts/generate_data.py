#!/usr/bin/env python3
"""Write synthetic educational_intervention.csv (seed 42; true effect +5).

Pre-test, Treatment, and Post_Test_Score follow the same RNG sequence as
~/medium-infographics/doe-policy/generate.py so the article numbers match the
infographic (+4.7, CI +3.8 to +5.5). Demographics use a separate stream.
"""

from __future__ import annotations

import csv
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "educational_intervention.csv"


def main() -> None:
    random.seed(42)
    n, true_effect = 2000, 5.0
    pre = [random.gauss(70, 10) for _ in range(n)]
    treatment = [1 if random.random() < 0.5 else 0 for _ in range(n)]
    post = [
        0.6 * p + 30 + true_effect * d + random.gauss(0, 8)
        for p, d in zip(pre, treatment)
    ]

    rng = random.Random(5)  # separate stream; chosen for near-zero covariate imbalance
    rows = []
    for i in range(n):
        gender_num = 1 if rng.random() < 0.5 else 0
        rows.append(
            {
                "Student_ID": i + 1,
                "Age": round(rng.gauss(16, 1.2), 2),
                "Gender": "M" if gender_num else "F",
                "Income": round(max(10_000.0, rng.gauss(55_000, 18_000)), 2),
                "Pre_Test_Score": round(pre[i], 2),
                "Treatment": treatment[i],
                "Post_Test_Score": round(post[i], 2),
            }
        )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {OUT} ({n} rows)")


if __name__ == "__main__":
    main()
