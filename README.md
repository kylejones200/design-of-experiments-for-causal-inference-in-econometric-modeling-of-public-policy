# Design of Experiments for Causal Inference in Public Policy

Corrected companion for:

https://medium.com/@kyle-t-jones/design-of-experiments-for-causal-inference-in-econometric-modeling-of-public-policy-278d7f497daa

- [`ARTICLE.md`](ARTICLE.md) — paste-ready rewrite
- [`MEDIUM_EDIT.md`](MEDIUM_EDIT.md) — live-post checklist
- [`figures/doe-policy.png`](figures/doe-policy.png) — article infographic

## What was wrong in the live post

The published code loads a dataset that already has `Post_Test_Score`, then draws a **new** random `Treatment` column and compares means. Labels drawn after outcomes exist are unrelated to who received the program, so the estimated effect sits near zero even when the intervention worked.

## What this reproduces

Synthetic `data/educational_intervention.csv` (2,000 students, seed 42, true effect **+5** points). Treatment is assigned **before** the post-test:

| Estimator | Result |
| --- | ---: |
| Real assignment ATE | **≈ +4.7** (95% CI ≈ +3.8 to +5.5) |
| Post-hoc random re-labels (mean of many draws) | **≈ 0.0** |

## Quick start

```bash
pip install -r requirements.txt
python scripts/estimate_ate.py
pytest
```

Regenerate the CSV (same seed path as the infographic):

```bash
python scripts/generate_data.py
```

## Figures

- `figures/doe-policy.png` — from `~/medium-infographics/doe-policy/` (commit `990c334`)

## Disclaimer

Educational/demo code only. Not financial, legal, or policy advice. The CSV is synthetic.

## License

MIT — see [LICENSE](LICENSE).
