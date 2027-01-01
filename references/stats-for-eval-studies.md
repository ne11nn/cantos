# Statistics for Evaluation Studies

The methods reference for any empirical study that measures **success rate vs. a condition** — robot-policy evaluation, model robustness sweeps, A/B comparisons over discrete trials. The bar here is set by two 2026 papers (Beyond Binary Success, arXiv 2603.13616; PhAIL, arXiv 2605.29710) that reframed under-powered success-rate comparison as statistically indefensible. Meet this bar before you claim that one condition beats another.

**Consult when:** designing or analyzing any success-rate / pass-rate experiment, choosing how many trials to run, reporting confidence intervals, or testing whether two factors interact.

---

## The one-paragraph version

Report a **Wilson score confidence interval** on every success rate. **Justify your trial count** with a power calculation and don't rank conditions whose intervals overlap. Use a **paired design** (same seeds/inputs across conditions) so the condition is the only thing that varies. For aggregate metrics, **bootstrap clustered at the episode/seed level**, never per-trial. To test whether two perturbations *compound*, fit a **logistic regression with an interaction term** and report **effect sizes**, not just p-values. Correct for multiple comparisons with **Benjamini-Hochberg FDR**. That is the whole discipline.

---

## 1. Confidence intervals on a success rate

A success rate is a binomial proportion. Do **not** use the naive normal approximation `p ± 1.96·sqrt(p(1-p)/n)` — it breaks near 0 and 1 (exactly where robustness studies live) and gives intervals that escape [0,1].

- **Default: Wilson score interval.** Well-behaved near the extremes, correct coverage at small n. `statsmodels.stats.proportion.proportion_confint(successes, n, method="wilson")`.
- **When you need guaranteed coverage:** Clopper-Pearson (`method="beta"`) — conservative, exact.
- Always report the interval, never the bare point estimate. A "70% success" with no n and no CI is not a result.

## 2. How many trials? (power, and why N=10 is indefensible)

The field-modal 10-20 rollouts per condition produce intervals so wide that ranking claims at that depth are not defensible. Worked example from PhAIL: at an observed 70% rate, a Wilson 95% CI is roughly [0.40, 0.89] at **N=10**, and you need **N≈380** to reach ±5 percentage points.

- **Run a power calculation before collecting data.** Decide the smallest difference you care about (e.g. a 10pp drop), then compute the n that resolves it at 95%. Tools: `statsmodels.stats.proportion.proportions_ztest` / power solvers, or just invert the Wilson width.
- You rarely need N=380 everywhere. The rule is: **(a)** report the CIs, and **(b)** state the precision honestly — if two conditions' intervals overlap, say they're indistinguishable at your n; do not rank them.
- Budget lever: more trials on the conditions near the decision boundary, fewer on the obvious ones.

## 3. Paired design — control the confounds

Hold everything fixed except the factor under test: **same seeds / initial states, same tasks, same checkpoint, same success criterion, same render backend** across all conditions. Reusing seeds across conditions makes the design *paired*, which enables paired tests (McNemar for binary, paired bootstrap) that are far more powerful than unpaired comparisons because they cancel per-seed difficulty.

Document every fixed knob in the methods section. Reviewers check that the only thing that moved is the thing you claim moved.

## 4. Bootstrap — cluster at the right level

For any derived/aggregate scalar (mean success across tasks, an AUC, a threshold estimate), use a **bootstrap CI** — but **resample whole episodes/seeds, not individual trials.** Trials that share a scene, a perturbation condition, or a policy rollout are correlated; per-trial bootstrap treats them as independent and produces **falsely narrow** intervals. Resample the cluster (the episode or the seed), then recompute the statistic, ~10k times.

## 5. Testing interaction / compositionality (the super-additivity question)

To ask whether two factors A and B degrade performance *more than the sum of their parts*:

- **Binary outcome (success/fail): logistic regression with an interaction term.** Model `success ~ A + B + A:B`. The sign and significance of the **`A:B` coefficient** is the answer: positive interaction on the failure scale = **super-additive** (they compound), zero = additive (the null), negative = sub-additive. Report the odds ratio / risk difference.
- **Continuous outcome:** two-way (factorial) ANOVA; the interaction F-test plays the same role.
- **Always report effect size, not just p.** For ANOVA: partial η². For logistic: odds ratio or absolute risk difference. A significant-but-tiny interaction is not a finding.
- **Identifiability caveat to disclose:** additive vs. multiplicative effects can be hard to separate in a fixed 2×2; a design that matches conditions on a common scale (e.g. matched perceptual distance) is the right mitigation — name it as such in limitations.

## 6. Multiple comparisons

A 50-80-condition sweep runs dozens of tests; uncorrected, false positives are near-certain. Apply **Benjamini-Hochberg FDR control** (`statsmodels.stats.multitest.multipletests(pvals, method="fdr_bh")`) — preferred over Bonferroni here because it's designed for discovery and is far less conservative at this many tests. Report the corrected q-values.

## 7. Stretch rigor: sequential stopping (SAVI / anytime-valid)

"Beyond Binary Success" introduces safe, **anytime-valid sequential inference** that lets you stop collecting trials once enough evidence accumulates — cutting evaluation burden up to ~70% with no loss of rigor, and generalizing past binary success to partial-credit metrics. Optional, but adopting it is both a budget-saver and a visible signal the work is current. Baseline discipline (Wilson CIs + episode-clustered bootstrap) is mandatory; SAVI is the upgrade.

---

## Reporting checklist (paste into the methods/results pass)

- [ ] Every success rate carries n + a Wilson CI
- [ ] Trial count justified by a power calculation; precision stated honestly
- [ ] Paired design documented (seeds/tasks/checkpoint/criterion/render all fixed)
- [ ] Aggregates use episode/seed-clustered bootstrap, not per-trial
- [ ] Interaction tested with a logistic interaction term (or factorial ANOVA); effect sizes reported
- [ ] Benjamini-Hochberg FDR applied across the condition matrix
- [ ] Seeds fixed and published; total compute (GPU-hours incl. failed runs) reported
- [ ] Limitations name the precision ceiling and the additive/multiplicative identifiability subtlety

## Tooling
`statsmodels` (proportion CIs, multipletests, ANOVA via `ols`/`anova_lm`), `scipy.stats`, `numpy` for the bootstrap, `pandas` for the condition table. All standard, all free.

## Sources
- Beyond Binary Success (Mar 2026) — https://arxiv.org/abs/2603.13616
- PhAIL (May 2026) — https://arxiv.org/html/2605.29710
- Vincent et al., How Generalizable Is My Behavior Cloning Policy? A Statistical Approach to Trustworthy Performance Evaluation (2024) — https://arxiv.org/abs/2405.05439
- NeurIPS Paper Checklist (error-bar / significance items) — https://neurips.cc/public/guides/PaperChecklist
