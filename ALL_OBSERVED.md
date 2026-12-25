# What if every available difference wave contributes?

The supplement's printed counts permit a **conditional two-sided p bound of .04847** for a larger deficit in the FCz novel-minus-standard wave than in the Pz target-minus-standard wave. This bound allows any correlation between the waves in each group. It depends on the counts, a normal model and outcome-independent missingness. The alternative counts consistent with the Pz test remove the guarantee at .05.

This is an exploratory, unadjusted comparison. Its conservative 95% interval under the printed counts reaches within 0.04 µV of zero. The result warrants checking the direct comparison against the actual data. It establishes neither equivalence at Pz nor a separation of attention mechanisms.

## Contrast and assumptions

Use the extracted **difference-wave amplitudes** in Supplement Table 4. Write X for FCz and Y for Pz. Let D denote the CI minus NH difference in X means less the CI minus NH difference in Y means. Use every available observation of each wave. The printed estimate is

    D = (7.34 − 14.75) − (8.32 − 10.32) = −5.41 µV.

In each group assume independent, identically distributed bivariate normal pairs and condition on a fixed observation pattern independent of the outcomes. The groups are independent. Their means, variances and correlations can differ. Test the null of zero population contrast and assume a positive sampling variance. Outlier-based selection, systematic differences between included and excluded cases or pronounced nonnormality could invalidate this calculation.

Let n count X observations, m count Y observations and k count children with both. The [common-case analysis](COUNTERREVIEW.md) uses only the k pairs for both means. Here an additional Y measurement contributes to its mean even if the child's X is absent. The two procedures can give different answers for the same data.

## Numerical bounds

Allow each mean and SD to vary by .01 µV in either direction. Then |D| ≥ 5.37 µV. The table gives approximate bounds, with counts ordered (n, m, k) and p rounded upward. The interval envelopes include the display uncertainty and round outward to .001 µV.

|Scenario|NH|CI|Variance estimate upper bound|Minimum df|Lower bound on absolute statistic|Two-sided p bound|95% envelope, µV|
|---|---|---|---:|---:|---:|---:|---|
|Printed counts|(27, 28, 27)|(25, 25, 25)|6.671456|24|2.07904|.04847|[−10.781, −.039]|
|Alternative Pz counts, least overlap|(27, 27, 26)|(25, 24, 24)|6.878857|23|2.04746|.05221|[−10.876, +.056]|

The alternative uses a Pz allocation of 27 NH and 24 CI, compatible with the reported pooled df of 49. Two different NH children could be missing at the two sites. A bound above .05 leaves the actual decision unresolved. Neither row identifies the analysis sample from the publication.

## Why the bound works

**1. Estimate the sampling variance.** Within each group, let Σ be the population covariance matrix of (X, Y). The covariance of the two available-case means is k times the within-child covariance divided by nm. Define the matrix

    A = [ 1/n       −k/(nm) ]
        [ −k/(nm)    1/m    ].

This is positive semidefinite since k² ≤ nm. The contribution to Var(D) is tr(AΣ). Replace Σ by the ordinary sample covariance S of the k complete pairs, with divisor k−1. Write V for the sum of tr(AΣ) across groups and Vhat for the sum of tr(AS). The estimate Vhat is unbiased for V. Under the model it is independent of D. The centered residuals of the paired observations are independent of their means by joint normality, and the extra observations are independent of those residuals.

**2. Bound the unknown sample covariances.** In a subset, the sum of squared deviations from its own mean cannot exceed the full sum of squared deviations from the full mean. With sX and sY the upper limits of the printed SDs, the paired SDs are therefore at most

    a = sX √((n−1)/(k−1)),     b = sY √((m−1)/(k−1)).

Cauchy–Schwarz bounds the magnitude of the paired sample covariance by ab. Thus

    Vhat ≤ U = sum across groups of [a²/n + b²/m + 2kab/(nm)].

The upper SDs (X, Y) are (5.57, 4.54) for NH and (5.48, 3.06) for CI. The [independent R calculation](analysis/extend.R) evaluates the same expression as a sum of squared mean weights. U bounds the observed variance **estimate**. The following argument accounts for its sampling uncertainty.

**3. Obtain a conservative reference distribution.** For each group, an orthogonal rotation of the k normal pairs separates the scaled mean and k−1 independent centered normal contrasts with covariance Σ. The sum of their outer products is (k−1)S. Let B be the symmetric square root of Σ. Diagonalize BAB to obtain

    tr(AS) distributed as the sum over j of λⱼ Qⱼ,
    Qⱼ distributed as χ² with k−1 df divided by k−1.

Here the λⱼ are nonnegative eigenvalues summing to tr(AΣ). Consequently Vhat/V is a weighted average of such Qⱼ across both groups, with fixed nonnegative weights summing to one.

Under the null D/√V is standard normal, independent of Vhat. For any c > 0 let h(x) = 2Φ(−c√x), where Φ denotes the standard normal distribution function. Its derivative −c φ(c√x)/√x increases for x > 0, so h is convex. Jensen's inequality bounds the expectation of h(Vhat/V) above by the weighted average of the expectations of h(Qⱼ).

Take ν to be the smaller of the two k−1 values. Each Qⱼ is a mean of at least ν independent squared standard normals. Conditional on those squares, the average of the means over all subsets of size ν is Qⱼ itself. Jensen's inequality again bounds each expectation above by E[h(χ²ν/ν)]. Thus

    Pr(|D|/√Vhat ≥ c) = E[h(Vhat/V)] ≤ 2 Pr(tν ≥ c).

Since U ≥ Vhat and 5.37 ≤ |D| for these printed values, the statistic 5.37/√U gives a conservative two-sided tail bound. Inverting the same inequality gives the interval envelope from −5.45 − tν(.975)√U to −5.37 + tν(.975)√U. The argument gives finite-sample coverage under the stated model. It does not cover post hoc selection among several contrasts or sample definitions.

## Scope and numerical checks

The normal-model facts used here are reviewed in Penn State's notes on the [multivariate normal](https://online.stat.psu.edu/stat505/Lesson04) and [sample means and covariance matrices](https://online.stat.psu.edu/stat505/Lesson05). The combination of a common-subset covariance estimate, a full-sample upper bound and the two Jensen steps is our derivation for this audit. It also applies directly to two independent normal samples of within-site paired differences. In that case each covariance term reduces to one ordinary variance divided by the group n.

The [full count table](results/all_observed.csv) holds FCz at 25 CI and 27 NH. A pooled Pz t test with 49 df requires 51 observations. With cohort caps of 25 and 28 that permits three allocations. For each one, the overlap in each group ranges from n + m minus the group size to min(n,m). The five resulting rows test the df constraint alone. The [counterreview](COUNTERREVIEW.md) separately checks which printed test values a particular allocation can match. We cannot infer overlap from a p value.

The p_ceiling column uses the minimum df and a numerical Student tail. The rational_p_ceiling column reduces odd df to the next smaller even df using the same subset convexity argument. For the alternative row above, these give .05220063 and .05273760 respectively. Neither excludes .05. With the printed counts, both use 24 df. The conservative interval only just excludes zero, so the result depends on treating the specified summaries, models and sample definitions as fixed.
