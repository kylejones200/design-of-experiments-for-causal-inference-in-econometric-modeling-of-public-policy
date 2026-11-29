# Design of Experiments for Causal Inference in Public Policy

Companion code for the Medium article
[Design of Experiments for Causal Inference in Econometric Modeling of Public Policy](https://medium.com/@kyle-t-jones/design-of-experiments-for-causal-inference-in-econometric-modeling-of-public-policy-278d7f497daa).
The post as published, with its code, is in [`article.md`](article.md).

## What the article shows

Randomized assignment, made before the outcome is measured, is what makes a difference in
means causal. The case study evaluates an educational intervention on a synthetic dataset of
2,000 students with a true effect of +5 post-test points:

- **Balance checks** matched to variable type: standardized mean difference (SMD) and Welch t-test
  for age, income and pre-test score; chi-square and a proportion SMD for gender.
- **Average treatment effect** as the difference in mean post-test scores between the groups
  defined by the actual assignment, with a 95% interval and a Welch t-test.
- **Post-hoc re-labeling**: drawing a fresh random `Treatment` after the scores exist and comparing
  means. Repeated 1,000 times, the "effect" centers on zero and about 5% of draws look significant
  at 5%, which is the false-positive rate.

## Quick start

Requires [uv](https://docs.astral.sh/uv/).

```bash
uv sync --frozen
uv run python -m doe_policy      # numbers, output.log, figures/relabel_vs_assignment.png
uv run pytest -q
```

### Run the article's code as published

The post reads `educational_intervention.csv` from the working directory. Copy the bundled
dataset to the repo root under that name (the copy is git-ignored):

```bash
uv run python -m doe_policy.article_data
```

Then paste the post's blocks into `uv run python` from the repo root; the line
`data = pd.read_csv("educational_intervention.csv")` reads that file.

Options (defaults are the article's values): `--data`, `--regenerate` (rewrite the dataset from the
seeded generator), `--seed`, `--n-students`, `--true-effect`, `--n-relabels`, `--relabel-seed`,
`--figure`, `--no-figure`, `--output-log`. All settings live in `src/doe_policy/config.py`.

## Results

`uv run python -m doe_policy` prints:

```
Data: data/educational_intervention.csv
  n=2000 treated=991 control=1009
Balance checks
  Age              SMD = -0.003  Welch p = 0.946
  Income           SMD = +0.032  Welch p = 0.472
  Pre_Test_Score   SMD = -0.047  Welch p = 0.289
  Gender (share M) SMD = +0.006  chi-square p = 0.926
Treatment effect (real assignment)
  Estimated ATE: +4.665
  95% CI: +3.805 to +5.525
  Welch t = 10.631, p = 1.03e-25
Post-hoc random re-labeling (1000 draws)
  Mean effect: -0.013
  Significant at 5%: 5.9% of draws
Figure: figures/relabel_vs_assignment.png
```

The same lines are saved in [`output.log`](output.log) (`--output-log` writes them elsewhere).
The ATE of +4.7 with a 95% interval of +3.8 to +5.5 is the article's figure; the article's code
fences give the same ATE, t-test and gender balance numbers (`tests/test_article_parity.py`).

![Post-hoc re-labeled effects against the real-assignment estimate](figures/relabel_vs_assignment.png)

[`figures/doe-policy.png`](figures/doe-policy.png) is the infographic published with the article.

## Article section to code

| Article section | Code |
|---|---|
| Implementing Design of Experiments in Python (dataset) | `data.generate_student_rows`, `data.write_students_csv`, `data.load_students` |
| Randomization Check and Balance Tests | `analysis.check_balance`, `analysis.compute_smd`, `analysis.compute_share_smd` |
| Estimating the Treatment Effect | `analysis.estimate_ate` |
| Statistical Significance Testing | `analysis.estimate_ate` (Welch t-test) |
| Post-hoc re-labeling (infographic) | `analysis.simulate_post_hoc_relabels`, `plotting.plot_relabel_vs_assignment` |
| All sections | `config.RunConfig`, `cli.run_analysis` |

## Data

[`data/educational_intervention.csv`](data/educational_intervention.csv) is synthetic: 2,000
students, seed 42, true effect +5 points. Treatment is drawn before the post-test from the same
random stream as the pre-test and post-test; demographics come from a separate stream (seed 5).
`uv run python -m doe_policy --regenerate` rewrites it byte for byte
(`tests/test_data.py` checks this).

## Layout

```
article.md            the post as published
data/                 educational_intervention.csv (synthetic, seeded)
src/doe_policy/       config.py, data.py, analysis.py, plotting.py, cli.py (python -m doe_policy)
tests/                data, analysis, CLI, and parity with the article's code fences
figures/              relabel_vs_assignment.png (CLI), doe-policy.png/.svg (article infographic)
```

## Disclaimer

Educational/demo code only. Not financial, legal, or policy advice. The CSV is synthetic.

## License

MIT, see [LICENSE](LICENSE).
