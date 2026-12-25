# Do P3 responses distinguish automatic and controlled attention in children with cochlear implants?

**Independent post-publication audit** · [Badarni-Zahalka et al. (2025), Scientific Reports 15, 37563](https://doi.org/10.1038/s41598-025-24476-9) · [72 claims](claims.csv) · [Critical reassessment](SECOND_REVIEW.md) · [Reproduce](REPRODUCIBILITY.md)

[Eight scientific figures · PDF](plates/atlas.pdf) · [Figure data and vector files](PLATES.md) · [Excel workbook](workbook/Independent_Verification.xlsx) · [Calculation guide](workbook/WORKBOOK.md) · [Study registration](REGISTRATION.md)

## Abstract

**Question.** How well does the published evidence support selectively impaired automatic attention alongside preserved controlled attention after early bilateral implantation?

**Methods.** Two independent AI readings, source and figure checks, Python and R reconstructions, covariance sensitivity analyses and Lean proofs examined published results from 25 children with cochlear implants (CI) and 28 normal-hearing peers (NH).

**Results.** At FCz, the novel peak relative to standard was 4.74 µV smaller in the CI group. A conservative paired analysis gives p < .018 under explicit assumptions. Pz target amplitude allows a substantial reduction and its latency gap changes sign between sources. The direct comparison of responses depends on missing information about covariance and case inclusion.

**Conclusion.** The evidence supports a smaller FCz novelty response in this cohort. Preservation of controlled attention and a compensatory mechanism remain unproven. Speech associations require separate checks within each group.

|Endpoint|CI minus NH|Published test|Assessment|
|---|---:|---|---|
|FCz novelty amplitude|−4.15 µV|p = .003 in text, <.001 in Table 2|Lower in CI. Exact labels conflict.|
|FCz novelty latency|+9.73 ms|U = 297, p = .345|No detected shift.|
|Pz target amplitude|−1.857 µV|p = .163|No detected gap. Preservation remains unproven.|
|Pz target latency|−15.93 or +37.13 ms|U = 250, p = .075|Direction unresolved. Figure 2d favors Table 3.|

![Pz latency differences from prose and Table 3 on one scale. Target and standard differences reverse sign. Each bar shows a separate 95% Welch interval.](figures/latency.png)

The bars show **sampling uncertainty conditional on each source**. The separation of the two estimates reflects a reporting conflict. These are alternative descriptions of one study. The [published latency tests](ERP_AUDIT.md) use ranks. Our added intervals estimate mean differences at nominal sample sizes.

## Why the distinction matters

The first question on p. 2 concerns **novel relative to standard**. The [paired calculation](SECOND_REVIEW.md) compares separately measured peak amplitudes. It assumes that the summaries within each site describe the same children and that paired differences are normally distributed within independent groups. The FCz result survives every correlation and count allocation examined under these conditions.

A difference between two group effects needs its own test. We found no direct test of the FCz novel gap minus the Pz target gap. The estimated contrast is −2.293 µV. The same marginal summaries allow p = .223 at within-group correlation zero or p = .0093 at .8. The [review](REVIEW.md) shows the sensitivity curve. Subtracting a separate standard peak at each site also leaves the comparison sensitive to covariance.

**Difference waves give conditional support.** The [all-observation analysis](ALL_OBSERVED.md) gives a two-sided p upper bound of .04847 under the printed counts, normality and outcome-independent missingness. This is an exploratory calculation. The guarantee disappears with [alternative counts that fit the published test](COUNTERREVIEW.md) or a Bonferroni correction for two comparisons. [Other correction rules](SECOND_REVIEW.md) can give a different answer. The [group colors in the supplement](WAVEFORMS.md) also merit verification.

The Pz target 90% Welch interval spans −4.099 to +0.385 µV. Declaring equivalence would require an independently defensible margin. Figure 2c also places the target means near 3 µV, far from Table 2. The table remains a conditional source.

The speech-in-noise and forward-span disadvantages survive the checks. The digit-span group F is about 11.57 under the complete-case model, compared with 23.88 reported for both group and forward span. Pooled speech correlations cannot establish individual prediction. The [within-color checks](VISIBLE.md) show more evidence of a positive trend for target than novelty amplitude.

## How to check the results

Start with [page A](plates/A_latency.pdf) for the sign change and [page B](plates/B_transposition.pdf) for all 12 matching latency entries. In a copy of the workbook, compare Summary D10 and D11, then follow the formulas to Latency and Inputs. The Checks tab compares 153 live calculations with Python and R. To test the role of covariance, change the two correlations in Guide C11 and C12. The [full sensitivity map](plates/E_covariance.pdf) uses 6,561 possible pairs.

The [likely matching registration](REGISTRATION.md) describes the main outcomes. It postdates study completion by 464 days and manuscript receipt by 15 days. The record cannot establish the date of the original analysis plan.

## Audit trail

|Start here|Contents|
|---|---|
|[Registry comparison](REGISTRATION.md) · [Field ledger](data/registration.csv)|Timeline, alignment of primary and secondary outcomes, eligibility and data access|
|[Second review](SECOND_REVIEW.md) · [Waveform check](WAVEFORMS.md) · [Derivation](ALL_OBSERVED.md)|Limitations of the first audit, new tests and conclusions that changed|
|[Plan](PROTOCOL.md) · [Eight precedents](PRECEDENTS.md) · [Sources](DATA.md)|Prior knowledge, pinned revisions, frozen extractions and adjudication|
|[ERP](ERP_AUDIT.md) · [Figures](FIGURES.md) · [Scatterplots](VISIBLE.md)|All cells, EEG processing, figure calibration and measurement limits|
|[Statistics](STATISTICAL_NOTES.md) · [Counterreview](COUNTERREVIEW.md) · [Impact](IMPACT_ASSESSMENT.md)|Test reconstruction, competing explanations and subsequent citation|
|[Proofs](PROOF_STATUS.md) · [Verification](REPRODUCIBILITY.md) · [Clean run](verification/extension-clean.txt) · [Release](RELEASE.md)|Formal scope, replay commands, checksums and AI contributions|
|[Inputs](data) · [Code](analysis) · [Results](results) · [Logs](verification) · [References](references.bib)|Aggregate evidence and reproducible computations|

This AI-assisted audit has no independent human peer-review claim. It evaluates public reporting. No original EEG or complete paired study dataset was available. No inference about intent is made.
