# Could other analyses explain the discrepancies?

**The most favorable reading still leaves two separate questions.** The difference waves can give fairly strong evidence that the group gap is larger at FCz for novel stimuli than at Pz for targets. This depends on sample membership, model and estimator. The [all-observation bound](ALL_OBSERVED.md) allows any within-group correlation. Even a successful comparison of those gaps would leave open whether the target response is close enough to count as preserved.

## Scope

A separate AI reviewer examined the [article](https://doi.org/10.1038/s41598-025-24476-9), archived PDF, [supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC12569192.1/41598_2025_24476_MOESM1_ESM.docx), [protocol](PROTOCOL.md) and frozen readings [A](readings/a.md) and [B](readings/b.md). This review knew the suspected discrepancies. It was independent of the initial extractions and used separate numerical work. It provides an adversarial check within the same AI-assisted project, with no claim of human peer review.

These are **post hoc sensitivity analyses**. The [verification script](analysis/countermodels.py) checks the [numerical examples](verification/countermodels.txt) using aggregate moments. The constructed inputs are possibilities, never replacements for published observations. Each example tests only the constraints named below. NH denotes normal hearing and CI denotes cochlear implant use. Sample sizes are NH/CI unless specified. No child-level data were inferred.

## A direct comparison could favor a difference

Define each group gap as CI minus NH. Compare the FCz novel gap with the Pz target gap by subtracting the latter from the former. A site-specific group by stimulus test does not give this contrast. Even a joint group by site by stimulus test over all three stimuli would answer a broader question. The diagonal contrast changes both site and stimulus, and the stimuli differ in acoustics and response requirements. Its interpretation as a difference between attention mechanisms would require further evidence.

**Raw responses.** The following two-sided Welch tests use printed means and SDs, the same nominal 28/25 children in both cells and the indicated correlation within each group. Only the latency source changes between the last two rows. These tests concern means. The original latency tests use ranks.

| Source | Difference of gaps | p at correlation 0 | p at correlation .8 |
|---|---:|---:|---:|
| Table 2 amplitude | −2.293 µV | .2230 | .0093 |
| Table 3 latency | −27.40 ms | .2640 | .0185 |
| Page 5 latency | +25.66 ms | .3073 | .0305 |

Within-site covariance information alone need not narrow that range. For any two positive definite site covariance matrices, take the standardized focal measurements to have correlation ρ. Regress the remaining measurements in each block on its own focal measurement, with residuals independent between blocks. This construction preserves both blocks and allows any ρ in [−1,1]. It is a second-moment argument only. It does not reproduce the ranks, peak restrictions or missingness. In particular, the site-specific degrees of freedom suggest unequal sample sizes.

**Difference waves on common cases.** Supplement Table 4 gives 27/25 for FCz and 28/25 for Pz. If these counts hold within the stated cohort, only one NH observation is absent at FCz. Let δ be the change in the NH Pz mean when restricted to the common 27, in µV. With s the full NH Pz sample SD, the common sample variance is

    s_common² = (27/26)(s² − 28δ²),     |δ| ≤ s/√28.

This follows by splitting the total squared deviations into within-subset and between-subset sums. The signed contrast on common cases is −5.41 + δ µV using the printed values. Two feasible moment scenarios at δ = .35 (omitted value .87 µV) give p = .00815 for zero correlation in both groups and p = .05059 for correlation −.98 in both. The second case is deliberately extreme. It shows why an unconditional rejection needs more information.

There is also a **positive result under a weak sign assumption**. If both within-group correlations on common cases are nonnegative, allow every mean and SD to move a full last digit in either direction. Then the magnitude is at least 5.41 − .04 − 4.54/√28 > 4.51 µV. The variance of the estimated contrast is at most

    (5.57² + (27/26)4.54²)/27 + (5.48² + 3.06²)/25.

Thus the absolute Welch statistic exceeds 2.40 with at least 24 degrees of freedom. This suffices at two-sided .05 before multiplicity adjustment. The sign assumption is unverified. The Pz degrees of freedom also challenge the counts.

In fact, Pz t(49) is compatible with **27/24** if the two means differ by 2.003 and the SDs are 4.534 and 3.054. This gives t = 1.8262, p = .07392, d = .5123 and limits [−.201, 4.207], all matching after rounding. FCz at 27/25 also works with a difference of 7.412 and the printed SDs. These possibilities leave the membership of the common sample unresolved. Extracting peaks after waveform subtraction could explain why these means do not equal differences of separately measured peaks. The peak rule and actual counts are needed.

**Using all observations.** For the same printed allocation, a normal model with fixed outcome-independent overlap gives an unadjusted two-sided p bound of .04847 without assuming a correlation sign. The common-case examples above concern a different statistic that can drop an observed Pz value. The [derivation](ALL_OBSERVED.md) and [count analysis](results/all_observed.csv) show why the test-compatible allocation of 27/24 at Pz gives no such guarantee. The [waveform comparison](WAVEFORMS.md) adds an independent reason to verify the arrays used for subtraction.

## Could several valid ANOVA outputs have been combined?

An [independent R fit](analysis/extend.R) uses orthogonal residual coordinates and base R multivariate linear models. It recovers the proposed univariate and multivariate statistics for all three constructions below, including the pairwise features specified in the code. The covariance choices come from the same hypothetical models. Agreement establishes feasibility of selected features only.

Yes for much of Table 2 and page 4. We tested this explanation by fitting hypothetical positive definite covariance matrices to the reported summaries, then checking the outputs directly. Assume an ordinary two-group design within each site, with the same children across the three stimuli, unweighted group means for the stimulus effect, sample SDs and pooled residual covariance S. Write a for the sum of the group mean vectors, d for their difference, h = 1/n + 1/m and k = n + m − 2. Let P subtract the mean across the three entries. Let C take novel minus standard and target minus standard. For x equal to a or d, respectively, the stimulus and interaction statistics are

    univariate F    = xᵀPx / [h tr(PS)]
    multivariate F  = (k−1)(Cx)ᵀ(CSCᵀ)⁻¹(Cx) / (2kh)
    group F         = (sum d)² / [h sum of all entries of S].

The uncorrected univariate degrees of freedom are (2, 2k). Greenhouse–Geisser scales both by the same ε. The multivariate degrees of freedom are (2, k−1). Each multivariate hypothesis here has rank one, so Wilks Λ = 1/[1 + 2F/(k−1)] and Pillai trace = 1 − Λ for the corresponding multivariate F. Changing between these two multivariate criteria alone cannot generate two F pairs.

| Hypothetical sample | Univariate F for stimulus and interaction | Multivariate F | Wilks Λ | Group F |
|---|---|---|---|---:|
| FCz 26/24 | 77.4984, 13.5536 | 61.0007, 11.2877 | .278104, .675527 | 1.3561 |
| Pz 27/25 with one changed SD | 71.9369, 1.7361 | 127.7695, 1.7542 | .160899, .933183 | .1902 |

- **FCz** admits both F pairs using means and SDs within nearest-rounding intervals. The model also matches the three prose mean differences and p values. This requires reading the table's within-subject F values as univariate while its degrees of freedom come from the multivariate calculation. The explanation leaves the novel table p < .001, effect-size labels and intervals unresolved.
- **Pz** admits the table's F values, the prose stimulus Λ and the corrected numerator df 1.65 if, for example, the NH target SD were 4.95476 instead of 5.28. Alternatively, keep NH at 5.28 and change the CI target SD from 4.46 to 4.03578. Either example reproduces all three pairwise differences, SEs and p values. The model gives uncorrected interaction p = .18147, corrected p = .18755 and corrected df (1.651, 82.55). It cannot justify attaching denominator 49 to that corrected numerator. The two working examples preclude identifying which input to change.

**Why retaining all Pz SDs fails in this model.** The group F fixes the sum of entries of S. Hence the univariate denominator is h tr(S) − (sum d)²/(3 F_group). Bound tr(S) below using the lower SD limits, allow |sum d| up to 1.010 and group F down to .189. Bound each numerator above using one third the sum of squared pairwise differences, increasing each absolute difference by .004. These bounds allow one full displayed unit in either direction. Exact rational calculations at both possible allocations totaling 52 (27/25 and 28/24) give upper bounds 69.08 and 1.674. Both fall short of the table. This exclusion assumes the summary and model samples coincide. Descriptives from a larger sample or different preprocessing could break that link.

**Confidence intervals.** The implied multipliers of the model SEs are 2.076, 1.573 and 2.263 at FCz, in novel, target, standard order. One common confidence coefficient cannot explain that example. At Pz the printed SEs give a stronger check. Even allowing .001 error in each limit and SE, the target multiplier is at most 2.5995/1.310 and the standard multiplier at least .902/.454. The former is smaller. Different effective degrees of freedom, resampling or separate interval calculations could alter the widths. The contrast tables with per-row df and adjustment settings would resolve the issue.

## How much can a plotting or labeling error explain?

- **Latency.** A Pz group swap in prose exactly recovers the FCz descriptive rows, including all six SDs. It leaves the Pz U values in place. Figure 2d's target means look roughly 555 ms for CI and 520 ms for NH, allowing about 10 ms reading error, favoring Table 3. U values alone do not fix the signed mean differences. Figure 2c's target amplitude centers near 3 µV for both groups differ substantially from the Pz table even allowing 1 µV reading error. An exchange of colors cannot raise both centers to 9–11 µV. Neither observation identifies the correct data export.
- **Span versus Pz target.** The fitted line in Figure 1b visually rises from about 7.5 to 13.5 µV over scores 5 to 16. Allowing ±.5 µV and ±.25 score at each endpoint gives a slope below .67. An ordinary unweighted least-squares line with an intercept has slope r times the ratio of sample SDs. At r = .553, the reported CI summaries imply about 1.29 µV per point. Even conservative full-digit bounds give slopes above 1.27 for CI alone and 1.11 for both groups pooled at 28/25. This check uses the drawn line only. It complements the marker count in reading B. The line and annotation could refer to different samples, a different fit or transformed variables.

## Can the correlation adjustments be reconciled?

The method names four neural outcomes without publishing the full families. Interpretations below use standard unweighted Benjamini–Hochberg (BH).

- For CI forward span versus Pz target, Pearson r = .5534 at n = 25 gives raw p = .004110. In a four-test family, first rank with no later reduction gives .01644. Both round as needed for the .004 text and .016 caption. Starting with the printed .553 exactly gives .01657 and would round differently. The .001 in prose cannot be a BH adjusted value for the same raw .004. Treating a threshold or a value from another test as the adjusted p would require clarification.
- For Figure 5, .0125 and .025 are exactly the rank-one and rank-two thresholds at .05 with four tests. If they are instead adjusted values in one such family, the larger value must have rank at least two. For FCz r near .368, n = 50–53 and the usual two-sided t reference, raw p is at most .00876, even allowing .001 variation in r. The BH value is then at most twice that, below .025. This comparison uses an approximation for Spearman and does not cover exact or resampled tests.
- A larger family can reproduce both labels. For example, take 12 ordered raw values beginning with the target t-reference p at n = 53 (.003002), .00308, .003125, the novel p at n = 50 (.008556), 1/96 and seven values of .5. BH gives .0125 for target and .025 for novel. The ten added values are hypothetical. Family membership and ranks matter.

Pooling the groups also introduces covariance through their different means or mean ranks. A common regression line cannot establish that speech and P3 covary within either group. The reported CI span association is a more specific claim, weakened by the figure ambiguity. No held-out prediction test follows from any of these correlations.

## Could smaller discrepancies have benign numerical explanations?

**Digit span.** Integer scores offer a stringent check on Table 1. With complete 25 CI and 28 NH observations, nearest rounding and sample SDs, each marginal sum and sum of squares is unique. An integer and its square have the same parity. Inverting the rounded interaction F then restricts the summed raw cross-products to [5593.9912, 5594.0885], leaving only 5594. These necessary moment conditions give forward F = 23.8795, backward F = 1.8698, task F = 5.7568 and interaction F = 10.6559. Both simple intervals round as printed. The group statistic becomes **11.5542** (p = .00132). The slight shift from the calculation using rounded inputs is expected. This check concerns aggregate moment compatibility, without asserting an integer dataset was recovered. A repeated forward statistic could explain the group entry. Rescaling sums to averages leaves the F ratio unchanged. A covariate model, transformed scores or another sample would require its own output.

**Sex counts.** A hypothetical NH split of 12/16 in place of 10/18 with CI unchanged gives Pearson χ² = .25959 and p = .61040. That makes a reporting difference plausible without identifying a correction. Reversing the order of both categories leaves χ² unchanged. Matching by recruitment criteria does not specify discordant pairs.

**Interpolation.** If 13 represents a total across 53 children, counts in [0,3] obey x² ≤ 3x. The sample SD is at most .830, too small for .89. A missing decimal is arithmetically possible. Hypothetical frequencies 10, 22, 16 and 5 for counts zero through three give mean 1.302 and SD .890. No frequency table or denominator establishes that interpretation. The preprocessing record is needed.

The decisive missing evidence is the actual endpoint overlap, the within-child covariance of the focal outcomes, a prespecified equivalence margin with independent justification, the model and contrast outputs, and the full correction families. Resolving a reporting discrepancy can strengthen confidence in an observed group difference without establishing preserved function or its mechanism.
