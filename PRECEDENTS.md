# Methods drawn from eight earlier audits

On 25 December 2026 we resolved each public `main` revision through the GitHub connector and retrieved the README, methods or verification notes and source code by commit. All eight were accessible. The links pin the inspected versions. This was a review of methods. We did not rerun those repositories, import their patient data or use their findings as evidence about these children.

## Shannon 1995

[`a8aef321c84de2bda75e9987e082bbfe9d290636`](https://github.com/mi-rae-lab/shannon-1995-audit/commit/a8aef321c84de2bda75e9987e082bbfe9d290636)

[README.md](https://github.com/mi-rae-lab/shannon-1995-audit/blob/a8aef321c84de2bda75e9987e082bbfe9d290636/README.md) · [ANALYTIC_PROOFS.md](https://github.com/mi-rae-lab/shannon-1995-audit/blob/a8aef321c84de2bda75e9987e082bbfe9d290636/ANALYTIC_PROOFS.md) · [ShannonAnalytic/Grades.lean](https://github.com/mi-rae-lab/shannon-1995-audit/blob/a8aef321c84de2bda75e9987e082bbfe9d290636/ShannonAnalytic/Grades.lean#L20-L46) · [CheckAnalytic.lean](https://github.com/mi-rae-lab/shannon-1995-audit/blob/a8aef321c84de2bda75e9987e082bbfe9d290636/CheckAnalytic.lean)

The 1995 analysis uses the boundary of the printed F inequality. In the separate follow-up analysis, `gradeAtReal` carries a two-decimal t statistic through its entire half-unit rounding interval, with an explicit uncertainty case. Here a discrepancy at one displayed center is a diagnostic. A categorical arithmetic exclusion needs a bound over the relevant display interval. Keep numerical evaluation of distribution tails distinct from the propositions proved in Lean.

## Friesen 2001

[`f2d253f45ab3dfffebe0f3a46b72f3e4e9916a7c`](https://github.com/mi-rae-lab/friesen-2001-audit/commit/f2d253f45ab3dfffebe0f3a46b72f3e4e9916a7c)

[README.md](https://github.com/mi-rae-lab/friesen-2001-audit/blob/f2d253f45ab3dfffebe0f3a46b72f3e4e9916a7c/README.md) · [ANALYTIC_PROOFS.md](https://github.com/mi-rae-lab/friesen-2001-audit/blob/f2d253f45ab3dfffebe0f3a46b72f3e4e9916a7c/ANALYTIC_PROOFS.md) · [Friesen.lean](https://github.com/mi-rae-lab/friesen-2001-audit/blob/f2d253f45ab3dfffebe0f3a46b72f3e4e9916a7c/Friesen.lean#L11-L18) · [quick.sh](https://github.com/mi-rae-lab/friesen-2001-audit/blob/f2d253f45ab3dfffebe0f3a46b72f3e4e9916a7c/quick.sh)

The theorem `interactionConflict` accepts either a rounded or a truncated statistic under an explicit reference law. That separation matters when a denominator or correction is uncertain. Here each conditional reconstruction states its sampling model. Rounding and truncation are separate scenarios, and the calculation cannot choose the original analysis.

## Berg 2019

[`c9db428e194378e1b78b3b55586462bb8b52ae64`](https://github.com/mi-rae-lab/berg-2019-audit/commit/c9db428e194378e1b78b3b55586462bb8b52ae64)

[README.md](https://github.com/mi-rae-lab/berg-2019-audit/blob/c9db428e194378e1b78b3b55586462bb8b52ae64/README.md) · [CITATION_AUDIT.md](https://github.com/mi-rae-lab/berg-2019-audit/blob/c9db428e194378e1b78b3b55586462bb8b52ae64/CITATION_AUDIT.md) · [scripts/check_citation_sources.py](https://github.com/mi-rae-lab/berg-2019-audit/blob/c9db428e194378e1b78b3b55586462bb8b52ae64/scripts/check_citation_sources.py#L17-L43) · [FOLLOWUP.md](https://github.com/mi-rae-lab/berg-2019-audit/blob/c9db428e194378e1b78b3b55586462bb8b52ae64/FOLLOWUP.md)

The citation audit tracks which map pair was tested in quiet or noise. Its code checks the context of each citation against a specific source block. Here the equivalent identifying information is site, stimulus, response measure and group. A missing direct comparison stays unreported. Follow-up use requires evidence about the claim being cited, beyond a shared topic or a database link.

## Berg 2021

[`3aef8f145fce958306d547e3ffc8d57b1afc112e`](https://github.com/mi-rae-lab/berg-2021-audit/commit/3aef8f145fce958306d547e3ffc8d57b1afc112e)

[README.md](https://github.com/mi-rae-lab/berg-2021-audit/blob/3aef8f145fce958306d547e3ffc8d57b1afc112e/README.md) · [COUNTERREVIEW.md](https://github.com/mi-rae-lab/berg-2021-audit/blob/3aef8f145fce958306d547e3ffc8d57b1afc112e/COUNTERREVIEW.md) · [scripts/models.py](https://github.com/mi-rae-lab/berg-2021-audit/blob/3aef8f145fce958306d547e3ffc8d57b1afc112e/scripts/models.py#L158-L178) · [REPRODUCIBILITY.md](https://github.com/mi-rae-lab/berg-2021-audit/blob/3aef8f145fce958306d547e3ffc8d57b1afc112e/REPRODUCIBILITY.md)

A whole-model interpretation changes the hypothesis behind seven triples. The alternative moment constructions check residual feasibility, including positivity of principal minors. Here a proposed explanation must match the other quantities it would constrain. Varying an unreported covariance while holding the marginals fixed tests how much of a difference between responses can be identified. Such configurations are hypothetical.

## Gifford 2022

[`899ffb2b5a79e48fa8cfebd4a48763c623381528`](https://github.com/mi-rae-lab/gifford-2022-audit/commit/899ffb2b5a79e48fa8cfebd4a48763c623381528)

[README.md](https://github.com/mi-rae-lab/gifford-2022-audit/blob/899ffb2b5a79e48fa8cfebd4a48763c623381528/README.md) · [POSTHOC_AUDIT.md](https://github.com/mi-rae-lab/gifford-2022-audit/blob/899ffb2b5a79e48fa8cfebd4a48763c623381528/POSTHOC_AUDIT.md) · [scripts/reconcile.py](https://github.com/mi-rae-lab/gifford-2022-audit/blob/899ffb2b5a79e48fa8cfebd4a48763c623381528/scripts/reconcile.py#L5-L36) · [verify.py](https://github.com/mi-rae-lab/gifford-2022-audit/blob/899ffb2b5a79e48fa8cfebd4a48763c623381528/verify.py)

The reconciliation script hashes two readings, checks agreement on paired entries and retains units, locators and display widths. The post hoc analysis distinguishes absent marks from explicit negative statements. Here text, tables and panels retain separate source identities through adjudication. An inferred correction threshold and an adjusted probability have different evidential roles.

## McMurray 2024

[`7d438b7a489ac1b2f145c60c224b2ce9b6c9347b`](https://github.com/mi-rae-lab/mcmurray-2024-audit/commit/7d438b7a489ac1b2f145c60c224b2ce9b6c9347b)

[README.md](https://github.com/mi-rae-lab/mcmurray-2024-audit/blob/7d438b7a489ac1b2f145c60c224b2ce9b6c9347b/README.md) · [PREDICTIVE_VALIDATION.md](https://github.com/mi-rae-lab/mcmurray-2024-audit/blob/7d438b7a489ac1b2f145c60c224b2ce9b6c9347b/PREDICTIVE_VALIDATION.md) · [analysis/prediction.py](https://github.com/mi-rae-lab/mcmurray-2024-audit/blob/7d438b7a489ac1b2f145c60c224b2ce9b6c9347b/analysis/prediction.py#L38-L73) · [analysis/independent.py](https://github.com/mi-rae-lab/mcmurray-2024-audit/blob/7d438b7a489ac1b2f145c60c224b2ce9b6c9347b/analysis/independent.py)

The prediction study splits by participant and learns medians, scaling and principal components in the training fold. Here the evidence for an association is assessed separately at pooled and group levels. Prediction in a new child would need a held-out comparison with a defined baseline and training-only preprocessing. Group summaries cannot supply that experiment.

## Perkel 2025

[`a8654301f29f067e17df14d67eb9a020e5853fb5`](https://github.com/mi-rae-lab/perkel-2025-audit/commit/a8654301f29f067e17df14d67eb9a020e5853fb5)

[README.md](https://github.com/mi-rae-lab/perkel-2025-audit/blob/a8654301f29f067e17df14d67eb9a020e5853fb5/README.md) · [PROTOCOL.md](https://github.com/mi-rae-lab/perkel-2025-audit/blob/a8654301f29f067e17df14d67eb9a020e5853fb5/PROTOCOL.md) · [analysis/replay.py](https://github.com/mi-rae-lab/perkel-2025-audit/blob/a8654301f29f067e17df14d67eb9a020e5853fb5/analysis/replay.py#L21-L51) · [REPRODUCIBILITY.md](https://github.com/mi-rae-lab/perkel-2025-audit/blob/a8654301f29f067e17df14d67eb9a020e5853fb5/REPRODUCIBILITY.md)

The protocol specifies reproduction of reported field and fit quantities before introducing a spatial dimension estimator. The adapter keeps model scenarios separate. Here checks of printed statistics are distinguished from additional mean-based intervals, equivalence sensitivity and comparisons across responses. An audit estimator does not inherit the paper’s test label.

## Zhou 2016

[`0eff70c9341fd1d130d27717bfaeb7ea716ae74d`](https://github.com/mi-rae-lab/zhou-2016-audit/commit/0eff70c9341fd1d130d27717bfaeb7ea716ae74d)

[README.md](https://github.com/mi-rae-lab/zhou-2016-audit/blob/0eff70c9341fd1d130d27717bfaeb7ea716ae74d/README.md) · [PROTOCOL.md](https://github.com/mi-rae-lab/zhou-2016-audit/blob/0eff70c9341fd1d130d27717bfaeb7ea716ae74d/PROTOCOL.md) · [verify.py](https://github.com/mi-rae-lab/zhou-2016-audit/blob/0eff70c9341fd1d130d27717bfaeb7ea716ae74d/verify.py#L28-L58) · [AUDIT_HISTORY.md](https://github.com/mi-rae-lab/zhou-2016-audit/blob/0eff70c9341fd1d130d27717bfaeb7ea716ae74d/AUDIT_HISTORY.md) · [analysis/check.R](https://github.com/mi-rae-lab/zhou-2016-audit/blob/0eff70c9341fd1d130d27717bfaeb7ea716ae74d/analysis/check.R)

The first decision record discloses prior numerical leads and specifies two separate readings. The challenge routine changes individual records and tests rejection, and base R checks key quantities independently. Here prior awareness is recorded before calculation, original extractions are preserved before reconciliation, and independent computation and deliberately changed inputs test different failure modes.
