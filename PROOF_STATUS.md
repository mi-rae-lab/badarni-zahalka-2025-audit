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

Run `bash verification/formal.sh` after provisioning the pinned dependencies. The [verifier](verify.py) additionally checks a true rational inequality then requires rejection of its false opposite. The proofs cover mathematical implications. They do not certify clinical constructs, source extraction, arbitrary distribution tails, model choice, software equivalence, solver searches or the corpus of study data.
