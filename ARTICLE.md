# Design of Experiments for Causal Inference in Econometric Modeling of Public Policy

Public policy decisions often require understanding cause-and-effect relationships. Policymakers need to know whether a policy intervention works and how it influences social, economic, or health outcomes. Design of Experiments (DoE) provides a framework for establishing causality. It goes beyond observational studies by creating controlled environments where causal relationships can be tested.

In public policy, DoE involves deliberately manipulating one or more variables (treatments) while controlling others to measure their causal impact on an outcome. This approach minimizes confounding and selection bias, so decisions can rest on evidence rather than correlation alone.

This article covers theoretical foundations, a Python case study on an educational intervention, and how DoE informs decisions from social programs to public health campaigns and regulatory reforms.

![Randomize before the outcome, or you measure nothing — synthetic simulation of post-hoc re-labeling vs real assignment](figures/doe-policy.png)

## Why Design of Experiments Matters in Public Policy

Public policies aim to change behavior, improve social outcomes, or stimulate economic growth. To measure effectiveness, policymakers need causal relationships between interventions and outcomes. Observational studies suffer from confounding and selection bias. DoE addresses those problems by assigning treatment according to a known design — ideally a lottery — so that, *on average*, differences in outcomes are not explained by pre-existing group differences.

Examples of policy applications include:

- Evaluating the effectiveness of job training programs on employment rates.
- Measuring the impact of financial incentives on voter turnout.
- Assessing the effectiveness of public health campaigns in reducing smoking rates.
- Testing the impact of regulatory changes on business growth and innovation.

DoE provides causal evidence that helps policymakers:

- Test hypotheses about policy interventions.
- Measure the magnitude of policy effects.
- Optimize policy designs by experimenting with different treatments.
- Assess how far findings travel to broader populations.

## Types of Experimental Designs

### Randomized Controlled Trials

Randomized Controlled Trials (RCTs) are the gold standard for causal inference. They randomly assign participants to a treatment group (receiving the intervention) or a control group (not receiving it). Randomization makes the groups statistically equivalent *in expectation*, which removes systematic selection bias and balances confounders on average.

RCTs estimate the Average Treatment Effect (ATE) as:

**ATE = E[Y₁ − Y₀]**

- Y₁ is the outcome if treated.
- Y₀ is the outcome if not treated.

RCTs are widely used in public policy, from welfare programs to educational interventions and public health initiatives.

### Field Experiments

Field experiments apply randomized trials in natural settings rather than laboratories. They trade some control for external validity: results are more likely to generalize to the populations that policies actually reach. They fit voter mobilization campaigns, school programs, and many public health interventions.

### Quasi-Experiments

Quasi-experiments assign treatments without researcher randomization, using naturally occurring variation or policy changes as the assignment mechanism. Common designs include:

- **Regression Discontinuity (RD):** Exploits cutoffs in policy eligibility to estimate causal effects near the threshold.
- **Difference-in-Differences (DiD):** Compares changes over time between treated and untreated groups.

Quasi-experiments are useful when randomization is impractical or unethical. They do **not** rely on “weaker” assumptions than observational work in a general sense. They rely on *different* assumptions that usually cannot be tested directly — parallel trends for DiD, no sorting around the cutoff for RD, and so on. Those assumptions do the work that the lottery would have done.

### Factorial Designs

Factorial designs test multiple treatments and their interactions by varying two or more factors at once. They estimate:

- **Main effects:** The impact of each factor on the outcome.
- **Interaction effects:** How combinations of factors change the outcome.

They are useful for optimizing messaging strategies, incentive levels, or other multi-arm policy packages.

### Natural Experiments

Natural experiments occur when external events or policy changes create as-if-random treatment assignments. They rely on exogenous shocks — disasters, lotteries, abrupt legislative changes — to estimate causal effects when a researcher-run trial is unavailable.

## Key Concepts in Experimental Design

Randomization assigns participants to treatment and control by lottery. That balances observed and unobserved confounders **in expectation**, so the estimator of the average treatment effect is unbiased on average. It does **not** guarantee that every finite-sample difference is “due to the treatment.” Chance imbalance can still appear; that is why balance checks matter.

The control group is the baseline for comparison. It receives no treatment (or a placebo when one is feasible), so the contrast isolates the intervention’s effect under the design’s assumptions.

Blinding — keeping participants, and sometimes researchers, unaware of assignment — reduces placebo effects and analyst bias when it is feasible. Most policy experiments cannot be blinded. Job training, cash incentives, and school programs are visible to the people who receive them. In those settings, the design leans on randomization, measurement, and pre-specified analysis rather than double-blind protocols.

After randomization (and before interpreting outcomes), balance tests check whether covariates look similar across groups. Large imbalances are a warning that the realized lottery draw was unlucky, or that the assignment process was not what you thought.

The Average Treatment Effect (ATE) is often estimated as the difference in mean outcomes between the treatment and control groups:

**ATE = Ȳ_T − Ȳ_C**

- Ȳ_T is the mean outcome in the treatment group.
- Ȳ_C is the mean outcome in the control group.

## Implementing Design of Experiments in Python

This example evaluates an educational intervention on student performance. The dataset includes demographics, a pre-test score, a **treatment indicator that was assigned before the post-test**, and the post-test score. The companion file `educational_intervention.csv` is synthetic (2,000 students, seed 42, true effect +5 points) so the notebook is reproducible; the logic is the same for a real trial.

The critical rule: **use the treatment column that actually generated the outcomes.** Drawing a fresh random `Treatment` after `Post_Test_Score` already exists breaks the link between assignment and outcome. Labels drawn after the fact estimate noise, not the program. The infographic above shows that mistake: re-labeling 1,000 times centers the “effect” on zero while the real assignment recovers about +4.7 points.

```python
import pandas as pd
from scipy.stats import ttest_ind, chi2_contingency
import numpy as np
data = pd.read_csv("educational_intervention.csv")
treatment_group = data[data["Treatment"] == 1]
control_group = data[data["Treatment"] == 0]
print("Balance checks")
for cov in ["Age", "Income", "Pre_Test_Score"]:
    t, c = treatment_group[cov], control_group[cov]
    smd = (t.mean() - c.mean()) / np.sqrt((t.var() + c.var()) / 2)
    p = ttest_ind(t, c, equal_var=False).pvalue
    print(f"  {cov:15s} SMD = {smd:+.3f}  Welch p = {p:.3f}")
tab = pd.crosstab(data["Gender"], data["Treatment"])
chi2, p, dof, _ = chi2_contingency(tab)
pt = (treatment_group["Gender"] == "M").mean()
pc = (control_group["Gender"] == "M").mean()
smd = (pt - pc) / np.sqrt((pt * (1 - pt) + pc * (1 - pc)) / 2)
print(f"  {'Gender (share M)':15s} SMD = {smd:+.3f}  chi-square p = {p:.3f}")
```

If you are **planning** a future experiment and outcomes do not exist yet, randomize first, deliver the program, then collect outcomes. That order is what makes the contrast causal.

### Randomization Check and Balance Tests

Balance checks should match the variable type. Continuous covariates can use a t-test or — often clearer — a standardized mean difference (SMD). A categorical covariate such as gender needs a chi-square test (or a difference in proportions), not a t-test on text labels.

```python
def smd(a, b):
    pooled = np.sqrt((a.var(ddof=1) + b.var(ddof=1)) / 2)
    return (a.mean() - b.mean()) / pooled if pooled else 0.0

for covariate in ["Age", "Income", "Pre_Test_Score"]:
    t_stat, p_value = ttest_ind(
        treatment_group[covariate], control_group[covariate], equal_var=False
    )
    print(
        f"{covariate}: SMD = {smd(treatment_group[covariate], control_group[covariate]):.3f}, "
        f"p = {p_value:.3f}"
    )

table = pd.crosstab(data["Treatment"], data["Gender"])
chi2, p_gender, _, _ = chi2_contingency(table)
print(f"Gender (chi-square): p = {p_gender:.3f}")
print(table)
```

### Estimating the Treatment Effect

Compare mean post-test scores between the groups defined by the **actual** assignment:

```python
ATE = (
    treatment_group["Post_Test_Score"].mean()
    - control_group["Post_Test_Score"].mean()
)
print(f"Estimated ATE: {ATE:.3f}")
```

On the companion synthetic file this recovers about **+4.7** points (95% CI roughly +3.8 to +5.5), close to the true +5 built into the simulation.

### Statistical Significance Testing

A t-test evaluates whether the mean difference is large relative to sampling noise:

```python
t_stat, p_value = ttest_ind(
    treatment_group["Post_Test_Score"],
    control_group["Post_Test_Score"],
    equal_var=False,
)
print(f"Treatment effect: t = {t_stat:.3f}, p = {p_value:.3g}")
```

## Takeaway

Design of Experiments turns policy evaluation from correlation toward causality when treatment is assigned by a known design and outcomes are measured afterward. RCTs and field experiments use a lottery. Quasi-experiments and natural experiments substitute identifying assumptions — parallel trends, no sorting at a cutoff, as-if-random shocks — for that lottery. Factorial designs help when several policy levers move together.

Get the order right: check baseline balance, randomize (or justify the substitute assumption), deliver the program, measure, then compare. Re-labeling after the scores exist measures nothing.

*Companion: https://github.com/kylejones200/design-of-experiments-for-causal-inference-in-econometric-modeling-of-public-policy*
