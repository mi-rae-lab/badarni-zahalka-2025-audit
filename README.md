# Do P3 responses distinguish automatic and controlled attention in children with cochlear implants?

**Independent post-publication audit** · [Badarni-Zahalka et al. (2025), Scientific Reports 15, 37563](https://doi.org/10.1038/s41598-025-24476-9) · [57 claims](claims.csv) · [Reproduce](REPRODUCIBILITY.md)

## Abstract

**Question.** How well does the published evidence support selectively impaired automatic attention alongside preserved controlled attention after early bilateral implantation?

**Methods.** Two independent AI readings, source and figure checks, Python and R reconstructions, covariance sensitivity analyses and Lean proofs examined published results from 25 children with cochlear implants (CI) and 28 normal-hearing peers (NH).

**Results.** Novelty amplitude was lower at FCz. The Pz target amplitude interval allows a substantial reduction. The target latency difference changes sign between prose and table. The difference between amplitude gaps depends on unreported covariance. Difference waves give stronger conditional evidence for selectivity.

**Conclusion.** The novelty result stands. The report does not establish equivalence of controlled attention or a compensatory mechanism. Speech associations require separate checks within each group.

|Endpoint|CI minus NH|Published test|Assessment|
|---|---:|---|---|
|FCz novelty amplitude|−4.15 µV|p = .003 in text, <.001 in Table 2|Lower in CI. Exact labels conflict.|
|FCz novelty latency|+9.73 ms|U = 297, p = .345|No detected shift.|
|Pz target amplitude|−1.857 µV|p = .163|No detected gap. Preservation remains unproven.|
|Pz target latency|−15.93 or +37.13 ms|U = 250, p = .075|Direction unresolved. Figure 2d favors Table 3.|

![Pz latency differences from prose and Table 3 on one scale. Target and standard differences reverse sign. Each bar shows a separate 95% Welch interval.](figures/latency.png)

The bars show **sampling uncertainty conditional on each source**. The separation of the two estimates reflects a reporting conflict. These are alternative descriptions of one study. The [published latency tests](ERP_AUDIT.md) use ranks. Our added intervals estimate mean differences at nominal sample sizes.

## Why the distinction matters

A difference between two group effects needs its own test. We found no direct test of the FCz novel gap minus the Pz target gap. The estimated contrast is −2.293 µV. The same marginal summaries allow p = .223 at within-group correlation zero or p = .0093 at .8. The [review](REVIEW.md) shows the full sensitivity curve and explains why even the stronger [difference-wave case](COUNTERREVIEW.md) cannot establish equivalence.

The Pz target 90% Welch interval spans −4.099 to +0.385 µV. Declaring equivalence would require an independently defensible margin. Figure 2c also places the target means near 3 µV, far from Table 2. The table remains a conditional source.

The speech-in-noise and forward-span disadvantages survive the checks. The digit-span group F is about 11.57 under the complete-case model, compared with 23.88 reported for both group and forward span. Pooled speech correlations cannot establish individual prediction. The [within-color checks](VISIBLE.md) show more evidence of a positive trend for target than novelty amplitude.

## Audit trail

|Start here|Contents|
|---|---|
|[Plan](PROTOCOL.md) · [Eight precedents](PRECEDENTS.md) · [Sources](DATA.md)|Prior knowledge, pinned revisions, frozen extractions and adjudication|
|[ERP](ERP_AUDIT.md) · [Figures](FIGURES.md) · [Scatterplots](VISIBLE.md)|All cells, EEG processing, figure calibration and measurement limits|
|[Statistics](STATISTICAL_NOTES.md) · [Counterreview](COUNTERREVIEW.md) · [Impact](IMPACT_ASSESSMENT.md)|Test reconstruction, competing explanations and subsequent citation|
|[Proofs](PROOF_STATUS.md) · [Verification](REPRODUCIBILITY.md) · [Clean run](verification/clean.txt) · [Release](RELEASE.md)|Formal scope, replay commands, checksums and AI contributions|
|[Inputs](data) · [Code](analysis) · [Results](results) · [Logs](verification) · [References](references.bib)|Aggregate evidence and reproducible computations|

This AI-assisted audit has no independent human peer-review claim. It evaluates public reporting. No original EEG or complete paired study dataset was available. No inference about intent is made.
