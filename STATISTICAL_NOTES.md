# Statistical reconstruction

[Input rows](data) retain printed precision. [Audit outputs](results) distinguish reference tests, intervals and scenarios. CI means cochlear implant group. All gaps are CI minus NH unless the text names the reverse. Sample SD uses n−1. All two-sided reference tests use α = .05. Probability values below are approximate unless an exact algebraic statement is specified.

## Rules and numerical controls

For a printed value x with last unit u, enclose nearest rounding by [x−u/2,x+u/2] and truncation by [x,x+u] for positive x, reversed for negative x. Use exact counts and df except corrected fractional df. Closed endpoints include possible ties. [Fraction arithmetic](analysis/bounds.py) uses the decimal strings and outward display at eight places. Interval dependency can widen a bound. “Open” in [enclosures](results/enclosures.csv) means intersection, without guaranteeing a simultaneous solution. The countermodels sometimes widen to ±u for both policies. Witnesses within printed cells are examples. The actual analysis is unknown.

[Python and R](REPRODUCIBILITY.md) compare 233 original keys and 122 additional quantities in the [second review](SECOND_REVIEW.md). Independently, 60-decimal incomplete beta calculations checked SciPy tails for all 14 printed F rows and six correlations (maximum relative difference 5.43 × 10⁻¹⁵). This controls numerical sensitivity, without certified general tail bounds. One special F tail is bounded in [Lean](PROOF_STATUS.md). A reference p value for a reported coefficient cannot verify the coefficient itself.

## Demographics

The weighted mean is (25a+28b)/53. Total sample variance is [24s₁²+27s₂²+(700/53)(a−b)²]/52. The age inputs yield 9.4730 (1.8127) years and estimated IQ yields 122.17 (23.50). Only age has a reported combined comparator, 9.56 (1.86). The mean ranges 9.4680–9.4781 or 9.4730–9.4831 under the two policies. Variance ranges fail to reach the printed variance interval under nearest rounding but overlap under truncation. A pooled t on printed ages gives 1.208 versus 1.24. The one-decimal NH SD makes the squared t enclosures overlap under rounding. IQ gives |t| .9265 and p .3586.

[Supplement 1s aggregate checks](verification/sources.txt) reproduce 9 female and 16 male in CI and manufacturer counts 18/6/1. Testing age 9.9208 (1.8882) does not match CI 9.79 (1.81) even with nearest rounding of the individual fields. The testing range is 7.04–13.23, within the full-sample range. Implant ages average 1.4452 (.7199) and 1.5792 (.7410) years, ranges .47–3.01 and .61–3.02. Both means have rounding overlap with the article, while second-implant SD remains above .72 under nearest rounding. Centering is an orthogonal projection, so a vector of half-units bounds the SD perturbation by its Euclidean length divided by √(n−1). The 20 equal, four increasing and one decreasing pairs of printed ages need reconciliation with 22 simultaneous operations. Duration averages 8.498 (2.1695) years. Testing minus first or second age matches only 13 or 12 entries within display precision, respectively. The intended duration definition is unknown.

|Variable|Counts CI vs NH|Reported χ² and p|Pearson χ² and p|Yates p|Two-sided Fisher p|
|---|---|---|---|---:|---:|
|Sex|9/16 vs 10/18|.26, .610|.000469, .9827|1|1|
|Language|7/18 vs 10/18|.32, .574|.36076, .5481|.7597|.5722|
|SES|14/11 vs 12/16|.73, .392|.91289, .3393|.4964|.4142|

Using N(ad−bc)² divided by the product of all four margins, none of the printed χ² values follows under either display convention. Each retains the same .05 decision. Fisher's language p is close to the reported p but does not supply the χ². A matched-pair test would need discordance counts. [Categorical checks](results/categorical.csv)

## Digit span

Let A and B be the two signed group gaps, V₁,V₂ the pooled within-group variances and k = 1/25+1/28. The interaction tests the difference score. In a complete-case classical two-group, two-task model

    Vdiff = (A−B)² / (k Finteraction)
    Vsum  = 2(V₁+V₂) − Vdiff
    Fgroup = (A+B)² / (k Vsum).

The Type III task statistic uses the square of the sum of the two within-group task gaps divided by k Vdiff. These formulas give Vdiff 4.0590, Vsum 14.2276, pooled covariance 2.5421, Ftask 5.7558 and Fgroup 11.5675. The interaction is an **input**. With all displayed inputs varying, Fgroup lies within [11.2969,11.8464] for rounding or [11.2290,11.7737] for truncation. Both yield .001 < p < .002 at df (1,51). Inverting the group value 23.88 instead would require interaction F below 3.94. A changed covariance cannot reconcile both under these assumptions.

An additional [integer-score check](results/lattice.csv) recovers unique sums and sums of squares and a unique combined cross-product 5594 under nearest rounding. A constructed frequency table in the script verifies attainability. It contains no study records. The [counterreview](COUNTERREVIEW.md) gives the simple-effect intervals. Forward F = 23.8795, backward F = 1.8698, task F = 5.7568 and interaction F = 10.6559 all round as printed. Fgroup = 11.5542. Conditional on this model the omnibus difference survives, but its magnitude and reported p < .001 do not. The forward disadvantage is secure. The reported backward interval [−2.119,.402] does not establish practical similarity.

F = 23.88 implies partial η² .31891, consistent with prose .32 by rounding and table .31 by truncation. The table's task, interaction and backward values .10, .17, .04 fit nearest rounding. One policy does not explain every label. Reconstructed Fgroup around 11.56 implies η² around .185.

## Behavior, ranks and latency

Correct target responses are defined at 100–1200 ms. The printed RT difference of 63 ms and SE .033 s yield a raw interval approximately [−.003,.129] s. Its placement beside d obscures the unit. The displayed t(51) = 1.913 gives p .06137 and ordinary pooled d = t√k = .5264, disjoint from .54 under both policies. Another standardizer could change d. The printed means .73 and .67 s alone are too coarse to distinguish 60 from 63 ms. Accuracy describes correct rejections as well as hits but gives a target denominator. The actual scoring code is needed.

For the lower-ranked CI sample, mean ranks equal (325+U)/25 and (406+700−U)/28. Speech U = 9.5 gives 13.38 and 39.1607 and absolute rank-biserial .9729. Accuracy U = 319.5 gives 25.78 and 28.0893. Without ties, SD(U) = √3150 and z uses distance from 350, optionally minus .5. Half-integer U already indicates ties or midranks. Untied approximations are reference calculations. Accuracy p .5868 need not refute .569. Five hypothetical tie blocks of sizes 1,3,14,16,19 with CI counts 0,3,7,6,9 give U 319.5 and tie-adjusted normal p .568501 without continuity correction. [Reference ranks](results/ranks.csv) · [Hypothetical examples](analysis/scenarios.py)

All six latency U tests round to the printed probabilities without tie or continuity correction. A tie correction depends on the sum of t³−t over tie blocks. Exact algorithms and corrective choices are not specified. Their p labels are plausible. The Table 3 mean ranks sum to six in each group and site as three-level within-child ranks would. They cannot be two-group ranks with grand mean 27. The planned Friedman statistics and tie factors were not located. The [exact conditional enumeration](SECOND_REVIEW.md) gives upper bounds in three site/group cells and explicit ambiguity for CI at FCz under a within-child permutation model. The listed partial η² values .14, .13, .19, .10, .11, .15 do not follow from simply substituting uncorrected U z² and n = 53 into χ²/(χ²+n−1). FCz standard gives .0877 by that proxy or |z|/√53 = .307. The source of the effect-size column remains unclear. Its only nominally significant latency test becomes .15 under [six-test Holm](results/holm.csv).

## ERP tests and early components

For a matching univariate test, η²p = Fd₁/(Fd₁+d₂). If the printed df are used literally, FCz stimulus gives .76732 versus .766 and FCz group .02747 versus .028, outside both display policies. FCz interaction and all three Pz table effects fit nearest rounding. For the rank-one multivariate reading with two response contrasts, Λ = d₂/(d₂+2F). The FCz prose pairs agree under rounding. A single multivariate interpretation cannot simultaneously use the table F values. Pz F(2,49) = 1.736 gives p .186886, outside .181. With d₁ = 2 the exact survival function is [d₂/(d₂+2F)]^(d₂/2). Compare its square to avoid square roots. [All F rows](results/F_checks.csv) · [Alternative models and interval checks](COUNTERREVIEW.md)

[Pairwise interval inversion](results/pairwise.csv) assumes a symmetric unadjusted t interval with site residual df. The FCz target interval implies p .349 rather than .463 at 48 df. Its actual adjustment cannot be inferred. For Pz target-minus-standard the printed n imply 51 pooled df and t ≈ 1.862. Its entire squared t enclosure misses the reported t under both policies. An alternative [case pattern](results/s4_counts.csv) can fit. Version 1.1 removes the earlier unequal-count approximation from the [contrast scenarios](results/contrast.csv). Its degrees of freedom lacked a coverage argument. We retain the [common-case calculation](COUNTERREVIEW.md) and separately provide the [all-observation derivation](ALL_OBSERVED.md).

Supplement 2s reports Levene F 4.183, p .046 and N1–P2 t(51) −1.843, p .071 or Welch t(41.94) −1.805, p .078. The latter gives [−1.224,.068] for NH minus CI from the reported SE, matching the note. The nominal SD reconstruction gives Welch p .0766. Supplement 3s gives N1 and P2 differences −6.00 and −1.79 ms. Printed t values imply p .30648 and .76237 versus .307 and .762. Small display differences leave both decisions unchanged. [SE and tail diagnostics](verification/scenarios.txt)

## Associations and multiple comparisons

[Reported coefficients](data/correlations.csv) and [reference calculations](results/associations.csv) are separate. Page 12 assigns Spearman to speech and accuracy, Pearson to span and RT. Page 5 uses an unqualified r for the first speech coefficient and subscript s for the second. The t reference r√((n−2)/(1−r²)) is exact for a Pearson null under bivariate normality and only a sensitivity approximation for ranks.

- At 53 pairs, speech r .368 and .400 give .00671 and .00300. Ordinary Fisher intervals differ from the two reported intervals. A hypothetical rank approximation with Fisher-z SE √(1.06/(n−3)), r .3679 at n 50 and .3998 at n 52 reproduces both intervals. These counts also fit the site df. This numerical fit cannot establish n or interval method.
- The CI span–target r .553 at 25 gives p .00414, approximate Fisher limits [.202,.778]. For four BH tests, .016 in Figure 1b is possible with a slightly different unrounded r. The prose .001 cannot be the adjusted value for raw .004 under standard unweighted BH. A different family alone cannot lower a given raw probability under that algorithm. The forward–speech ρ .512 at 25 yields approximate p .00889 and [.147,.754], close to p .009 and [.147,.757]. Its sample is inferred from sentence context only.
- Pooled and CI RT–target latency coefficients .06 and .043 have Fisher intervals approximately [−.214,.325] and [−.358,.431]. Pairwise n and the NH coefficient remain unavailable.
- [Standard BH](https://doi.org/10.1111/j.2517-6161.1995.tb02031.x) uses the capped reverse cumulative minimum of m p(j)/j. Rank cutoffs jα/m concern rejection, distinct from adjusted probabilities. [Alternative family sizes](results/bh.csv) pad unreported p values with zero or one for sensitivity. [The counterreview](COUNTERREVIEW.md) tests the four-outcome reading of Figure 5 and constructs a different compatible family. [Precision and n scenarios](results/correlation_ranges.csv) are conditional t-reference tails. No missing probability is declared nonsignificant.

The four-test Holm illustration uses the prose FCz amplitude .003 and yields .012. The table's <.001 would strengthen that comparison. Adjustment families in this audit do not identify the authors' procedure.
