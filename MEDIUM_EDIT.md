# Medium edit checklist

Paste from [`ARTICLE.md`](ARTICLE.md). Live post:

https://medium.com/@kyle-t-jones/design-of-experiments-for-causal-inference-in-econometric-modeling-of-public-policy-278d7f497daa

## Must-fix

1. **Treatment assignment bug.** Delete the lines that overwrite treatment after loading outcomes:
   ```python
   np.random.seed(42)
   data['Treatment'] = np.random.binomial(1, 0.5, size=len(data))
   ```
   Use the existing `Treatment` column (assigned before `Post_Test_Score`). State that the companion CSV is synthetic (seed 42, true effect +5) and that post-hoc re-labeling estimates noise (~0), not the program (~+4.7).
2. **ATE equations.** Both formula images are missing/blank after “RCTs estimate the ATE as:” and after the second ATE definition. Replace with text:
   - `ATE = E[Y₁ − Y₀]`
   - `ATE = Ȳ_T − Ȳ_C`
3. **“This chapter” → “This article”** (and drop book leftovers such as “3.5 Natural Experiments”).
4. **Gender balance.** Do not run `ttest_ind` on `Gender` text. Use a chi-square (or proportion difference); keep t-test/SMD for continuous covariates.
5. **Randomization claim.** Soften “any observed difference is due to the treatment” to unbiased **on average** / in expectation; note finite-sample chance imbalance.
6. **Quasi-experiments.** Replace “weaker assumptions” with **different, usually untestable** assumptions (parallel trends, no sorting around the cutoff).
7. **Blinding.** Add one sentence: most policy experiments (job training, cash incentives) cannot be blinded.
8. **Infographic.** Upload `figures/doe-policy.png` near the top (or after the intro). Caption idea: randomize before the outcome, or you measure nothing.
9. **Companion link.** https://github.com/kylejones200/design-of-experiments-for-causal-inference-in-econometric-modeling-of-public-policy

## Figures to upload

- `figures/doe-policy.png` — synthetic sim of post-hoc re-labeling vs real assignment; six designs; causal order strip

## Paste helper

```bash
python scripts/medium_paste.py
```

Open the local page, copy title / body, paste into the Medium editor.
