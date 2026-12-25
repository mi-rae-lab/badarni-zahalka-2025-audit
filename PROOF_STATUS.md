# Formal evidence

Lean 4.36.0 and mathlib at `fc4f59e577feb1a4956671bc04ac18aaaf8cd842` checked the following [statements](formal/Audit.lean). [Axiom queries](formal/Check.lean) and the [run record](verification/lean.txt) cover every named theorem. Each printed only propext, Classical.choice and Quot.sound. No project axiom, admitted goal or native decision oracle was used.

|Theorem|Checked implication|What remains external|
|---|---|---|
|meanBound|A finite nonempty unweighted mean is bounded by a common upper limit.|Units and denominator|
|interpolation|If every count is ≤3, a mean ≥12.5 is impossible.|Interpretation of the printed 13|
|twoTasks|The summed squared plus and minus vectors, divided by the same denominator, equal twice the sum of their separate second moments.|Center within each group to read these as pooled variances|
|mixedConstraint|The variance identity and two scaled F equalities imply the eliminated polynomial relation.|Classical mixed-model assumptions and the reporting of F|
|groupBound|Given that relation, variance sum ≥9.10, gap sum squared ≤3.55², gap difference squared ≤1.83², interaction ≥10.65 and k=53/700 imply group F <13.|[Rational enclosures](results/enclosures.csv) and displayed means supply the premises. The tighter bounds use Python.|
|covarianceEnvelope|Covariance between ± the SD product bounds difference variance by squared SD difference and squared SD sum.|Actual covariance, completeness and sampling distribution|
|bhFloor|The minimum of one and a nonempty suffix of m qⱼ/j is ≥p if 0≤p≤1, 1≤j≤m and every qⱼ≥p.|Whether a reported quantity is standard BH for that raw test|
|sexCounts|Pearson count expression is exactly 53/113050, below .255.|Choice of independence test and its tail|
|dropOne|Scalar mean and between-part correction for one omitted from 28.|Within-subset decomposition and the unknown omitted value|
|wilksBox|The rank-one equation 2FΛ=47(1−Λ) cannot hold for Λ≥.6755 and F≥13.5535.|This combines table and prose only conditionally. Separate models can work.|
|tableTail|For F in [1.7355,1.737], (49/(49+2F))⁴⁹ exceeds .182².|The F(2,49) tail identity is a statistical premise.|
|fczCounts|The variance envelope 6.54²/n + 6.21²/m is below 3.322 in the five count scenarios.|Paired samples, SD and count interpretation|
|fczSignal|Given that envelope and gap ≤ −4.70, gap² exceeds 2.578² times the variance estimate.|Mapping the table to paired differences|
|overlapPSD|The available-case mean-weight quadratic form is nonnegative for positive n and m and k² ≤ nm.|The observation pattern and model independence|
|waveSignal|The supplied printed-count variance bound and gap ≤ −5.37 imply gap² exceeds 2.078² times the variance estimate.|Subset SD inequality, covariance bound and count provenance|
|tail20|At t = 2.578 the squared transformed argument exceeds .4994². The degree-19 polynomial ratio gives a tail below .018 there.|Student substitution, antiderivative identity and monotonicity|
|tail24|At t = 2.078 the squared transformed argument exceeds .3904². The degree-23 polynomial ratio gives a tail below .049 there.|Same external steps and probabilistic premises|

### What connects the arithmetic to the test?

The [derivation](ALL_OBSERVED.md) states the probabilistic assumptions. For a positive t threshold and even ν, substitute u = t / √(ν + t²) in the Student density. The positive half-line becomes [0,1) and the integrand is proportional to (1 − u²)^(ν/2 − 1). If I is its integral from 0, the two-sided tail is 1 − I(u)/I(1). A lower bound on u thus gives an upper bound on the tail. Lean checks explicit rational polynomial evaluations at conservative lower arguments. The [expanded polynomial](analysis/contrasts.py) and a [separate recurrence](analysis/compact.py) give tighter numerical bounds using directed square-root enclosures. The two implementations must agree at eight upward-rounded decimal places for every shared row.

The 17 theorems cover selected mathematical steps. Lean does not prove Gaussianity, outcome-independent exclusions, the distributional argument, Jensen steps, the transformation of the integral or the tighter Python p bounds. The formal arithmetic is deliberately weaker than the analytical result. In particular the checked polynomial inequality is below .049 for the difference waves. The .04847 value uses the separate numerical calculation.

Run `bash verification/formal.sh` after provisioning the pinned dependencies. The [verifier](verify.py) additionally checks a true rational inequality then requires rejection of its false opposite. The proofs cover mathematical implications. They do not certify clinical constructs, source extraction, arbitrary distribution tails, model choice, software equivalence, solver searches or the corpus of study data.
