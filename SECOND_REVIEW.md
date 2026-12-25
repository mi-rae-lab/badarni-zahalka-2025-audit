# Critical assessment of the first audit

**The first audit was strong on source conflicts and conditional arithmetic. It left an important part of the paper's first question unanswered and sometimes used “reproduced” too generously.** Its cautious conclusion about preserved attention holds. The additional work strengthens the evidence for a smaller novelty response relative to standard and identifies a narrow set of assumptions under which a difference between responses can be detected.

This review evaluates [version 1.0.0](https://github.com/mi-rae-lab/badarni-zahalka-2025-audit/tree/4408a17bcadab44e9a497bb9f50579bb37602c99). It follows the [review amendment](PROTOCOL.md). All additions are exploratory. Three fresh-context AI reviews examined statistical inference, graphical evidence and replay. They shared a platform and access to the earlier audit. Independent implementations reduce some errors. Human peer review and replication on the recorded EEG remain outstanding.

## Where the original audit fell short

|Area|Judgment on 1.0.0|Action in 1.1.0|
|---|---|---|
|Source conflicts|Strong. The Pz latency sign conflict and repeated digit statistic survive scrutiny. A consistent table and plot can share the same input.|Keep both branches and the frozen readings. Extend the source checks to 99 additional entries with locators, units and numerical precision checks.|
|Novelty relative to standard|Incomplete. The novel peak and the peak of the difference wave were checked. Page 2 also motivates a comparison of the two separately measured peaks.|Bound the paired FCz contrast across correlations, reporting precision and candidate counts. Include a parallel Pz sensitivity analysis.|
|Selectivity|Mixed. The diagonal peak comparison and common-case counterexamples were informative. The unequal-count plug-in had no demonstrated coverage.|Retire the plug-in. Give a [model-based coverage argument](ALL_OBSERVED.md), enumerate overlaps and compare the four separate peaks.|
|Latency ranks|Incomplete. A rank-sum identity was much weaker than what Table 3 permits.|Enumerate exact conditional tails in two implementations and construct two moment-matched examples.|
|Figures and EEG|Limited. Separate graphical readings missed an algebraic consistency check.|Compare the main traces at matched times and test the [supplement's group colors](WAVEFORMS.md). Reconcile the ocular statistics in a hypothetical block model.|
|Behavior and correlations|The pooled-rank examples did not enforce the amplitude moments. The target panel suggested a positive within-group trend.|Match those moments too and retain the contrary [visual evidence](VISIBLE.md).|
|Evidence labels|Overstated for some rows. Constructed compatibility and reference probabilities could both be called reproduction.|Separate these grades in the [ledger](claims.csv). For example, B7 uses the interaction to constrain the covariance. It cannot independently confirm the interaction.|
|Computation|Good repeatability on a pinned system. Most of the first R comparisons involved simpler quantities. Decimal precision could change silently and a subprocess could use a different interpreter.|Check the central contrasts in R, refit three hypothetical site models, add a standard-library replay and challenge data and verdict changes. See [tests and limitations](REPRODUCIBILITY.md).|

## Five comparisons that answer different questions

Write Δ for the CI group mean minus the NH group mean. FN, FS, PT and PS denote separately measured FCz novel, FCz standard, Pz target and Pz standard peak-window amplitudes. A difference wave is formed by subtraction at each time before measurement. Its peak need not equal the difference between two separate peaks.

|Comparison|CI minus NH, µV|What the published margins support|
|---|---:|---|
|ΔFN − ΔFS|−4.740|Smaller novelty response relative to standard under the paired assumptions below|
|ΔPT − ΔPS|−2.317|Precision depends on covariance. The paper's second question focuses on the target itself. This subtraction is an extension.|
|ΔFN − ΔPT|−2.293|The [direct comparison of the two focal peaks](REVIEW.md) depends on cross-site covariance.|
|(ΔFN − ΔFS) − (ΔPT − ΔPS)|−2.423|The same uncertainty remains after accounting for each standard.|
|FCz novel difference-wave gap minus Pz target difference-wave gap|−5.410|The all-observation comparison gives a narrow conditional result. Sample membership matters.|

The estimates use overlapping data. They do not count as independent replications. No test of the difference between the two focal group gaps was located in the paper. An omnibus interaction over three stimuli at one electrode asks a different question.

### What can be learned without the paired covariance?

Assume the printed summaries describe the same paired children within each site and group, that children are independent, and that the paired differences are identically normally distributed within each group with positive variance. Differences in population variance between groups are allowed. The raw scores can have any within-group correlation consistent with their SDs. This analysis uses untransformed observations. If the table describes all children while a model uses a different subset, the table alone does not provide that subset's moments.

At FCz, the CI means give 6.40 − 2.61 = 3.79 and NH gives 10.55 − 2.02 = 8.53 µV. Allow ±.01 µV independently on every mean and sample SD, covering both rounding policies. By the covariance inequality, the sample SD of a difference is at most the sum of the two sample SDs. Hence

    |gap| ≥ 4.70
    estimated SE² ≤ 6.54²/nCI + 6.21²/nNH < 3.322.

The [count scenarios](results/within_site.csv) include the printed 25/28 and every feasible split of 50 under the cohort caps if residual df = 48 means n − 2. The smallest absolute statistic is above 2.578. The smaller of the group df is at least 21. The [normal-model derivation](ALL_OBSERVED.md) applies to the two independent sample variances of paired differences with one chi-square term per group. It justifies the smaller-df reference even when group variances differ. Reducing to 20 df gives the conservative two-sided bound **p ≤ .01792580**. The same inequality also bounds the usual Welch reference p, whose df are at least the smaller group df.

Even a Bonferroni adjustment for just the two parallel site comparisons gives an upper bound of .03585160. For three comparisons the analogous bound is .05377740, which is inconclusive. The actual family and the role of visual selection remain unknown. We have no distribution-free test of a population mean from these margins alone.

At Pz we use 25/28 and the feasible splits of 52 under the same df interpretation. The upper bound no longer settles the comparison. At nominal counts and printed centers, Welch p is .200 with correlation −1 in each group and .0124 with +1. These are endpoints of a sensitivity analysis. Neither is an estimate of the correlation.

### Do the two relative responses differ?

For a concrete demonstration, assume 25/28 complete pairs across sites and use just the four printed amplitude margins. Order the variables FN, FS, PT, PS. Give the two variables within each site correlation r, FN with PT and FS with PS correlation θ, and the remaining cross-site pairs correlation rθ. This is the Kronecker product of two positive definite two-variable correlation matrices for |r|, |θ| < 1. Each group uses its own printed SDs. Project onto (1, −1, −1, 1) and use a Welch reference.

With r = .5, moving θ from 0 to .5 to .8 gives **p = .1449, .0426 and .00221** for exactly the same −2.423 µV estimate. See [all nine scenarios](results/four_peaks.csv). These examples hold the within-site correlations fixed and use nonnegative correlations throughout. They illustrate what the margins leave unknown. They do not fit the full ANOVA, missingness or peak timing.

The [all-observation comparison](ALL_OBSERVED.md) instead uses the two difference-wave summaries. With the supplement's counts it yields a two-sided upper bound of .04847 even without a correlation sign restriction. At a Pz split that fits the reported test and least overlap, the bound rises to .05221. A bound above .05 leaves the decision open. The [common-case calculation](COUNTERREVIEW.md) changes the observations contributing to one mean. Its sensitivity to the omitted value is consistent with this result. All comparisons across sites change both stimulus and task demands as well as electrode.

**Does multiplicity necessarily remove the result?** No. In a hypothetical family limited to the paired FCz contrast and the all-observation wave comparison at printed counts, Bonferroni gives upper bounds .03585160 and .09693930. Holm instead tests the smaller probability against .025 and then the larger against .05. The smaller is bounded by .01792580 and both are bounded by .04846965. Both would therefore pass Holm under the combined model assumptions. We chose this illustrative family and procedure after seeing the results. The example shows why the procedure and the family must both be named.

### Equivalence still needs an external criterion

For a two-sided symmetric equivalence region, the infimum of the necessary half-width is the larger absolute endpoint of the 90% Welch interval. Strict inclusion requires a larger margin. At nominal counts this is 4.09932 µV for the Pz target. The [three count scenarios](results/equivalence.csv) give 4.09932 to 4.12335 µV at the printed centers. A conservative envelope for these infima is [4.0926, 4.1788] µV using ±.001 per mean, ±.01 per SD and the Welch df limits. These are sampling-model calculations conditional on Table 2. They neither specify what loss would be acceptable nor resolve the conflict with Figure 2c. A functioning target response and a practically important reduction could coexist.

## What can the latency ranks tell us?

Page 12 mentions within-group Friedman tests. Table 3 gives ranks without enough information to identify the actual software output. Assume three within-child midranks in ascending latency, complete at the nominal n, and exchangeable stimulus labels within each child under the null. Permutations are independent across children. This permutation null is stronger than equality of means. The hypotheses concern variation among stimuli within each group. Between-group U tests and the published effect sizes require their own assessment.

|Site and group|Rank sums for novel, target, standard|Feasible tie-count combinations|Range of tie-corrected Q|Largest conditional p, rounded up|
|---|---|---:|---:|---:|
|FCz CI|57, 50, 43|2,697|3.92–14.00|.155862|
|FCz NH|66.5, 62.5, 39|2,271|15.91–32.11|.000214|
|Pz CI|61, 60, 29|410|26.48–41.38|.000000240|
|Pz NH|73, 65, 30|118|37.36–48.65|.000000000067|

Nearest rounding gives unique half-integer rank sums. Truncation gives the same CI sums and no NH solution at these counts. The three small worst-case tails remain below .05 even multiplied by four. They say nothing about which pair differs, preservation or a difference of group effects.

**Calculation.** Center each rank at 2 and double it. Possible rows are permutations of (−2,0,2), (−1,−1,2), (−2,1,1) or (0,0,0), with counts i, j, k and the remaining complete ties. For the resulting vector of column sums z, the [tie-corrected Friedman statistic](https://support.minitab.com/en-us/minitab/help-and-how-to/statistics/nonparametrics/how-to/friedman-test/methods-and-formulas/methods-and-formulas/) is ||z||² / [4i + 3(j + k)]. For fixed counts the denominator is constant. Count assignments with squared norm at least as large as observed and divide by 6ⁱ × 3^(j+k). Keep only configurations reaching the observed vector. The [first algorithm](analysis/friedman.py) groups coordinates by symmetry and checks exhaustive small cases through five blocks. An [independent implementation](analysis/rankcheck.py) retains ordered coordinates in a bivariate polynomial and counts the complement. Both agree on counts, extremes and the exact fractions in the [output](results/friedman.csv).

**Adversarial check.** Rank-only minima need not respect latency means. The minimum at CI FCz requires seven untied rows and eighteen complete ties. All seven must place novel above target, contradicting the reported smaller novel mean. We also [constructed](analysis/rankmoments.py) two feasible continuous examples satisfying the three CI FCz means, sample SDs, midranks and 350–650 ms window. Ten complete ties at 470 ms with 15 untied rows give p = .04227. All 25 untied give .15586. The [examples](verification/rankmoments.txt) settle ambiguity for these selected summaries. They do not impose a 2 ms grid, NH observations, between-group U statistics, plots or distributional shape. They estimate no child's latency.

## Priorities for resolving the open questions

1. Obtain the endpoint-specific inclusion counts, overlap, transformations, paired covariance matrices and original contrast output. These could resolve the direct comparisons, the latency sign conflict and the difference-wave denominator.
2. Verify the time vectors, group labels and arrays behind Figures 2c, 3a, 4a and 2s. The color finding is sparse and cannot identify a processing error. Verify electrode counts, ICA ranks and interpolation logs before drawing conclusions about residual artifacts.
3. For functional associations, report per-group coefficients, complete-pair counts and the full correction families. The [new synthetic check](analysis/rankmeans.py) applies strictly increasing piecewise-linear maps with jumps to the earlier synthetic amplitude ranks. Each example also matches both Table 2 group means and sample SDs within 10⁻⁷ µV. The examples were fitted to these constraints and do not reproduce the plot, normality or any alternative sample.
4. Equivalence needs an independently defensible margin and a valid proxy. Prediction needs external or held-out evaluation. A causal account of compensation or a treatment benefit requires additional design evidence. Recovering a missing p value alone cannot answer these questions.
