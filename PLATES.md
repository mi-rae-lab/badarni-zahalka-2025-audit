# Eight graphical checks of P3 results

[Read all eight pages in a single vector PDF](plates/atlas.pdf) · [Original paper](https://doi.org/10.1038/s41598-025-24476-9) · [Claim index](claims.csv)

These are original plots of published summaries, analytical limits and graphical measurements. All numbers refer to children, group summaries or explicitly labeled scenarios. CI denotes the cochlear implant group and NH denotes normal hearing. A positive group difference means a higher value in CI. No children’s records are plotted.

|Plate and audit claims|Main question|Image|Vector files|Chart data|
|---|---|---|---|---|
|A · L4–L6|Which way does the Pz latency gap point?|[PNG](plates/A_latency.png)|[SVG](plates/A_latency.svg) · [PDF](plates/A_latency.pdf)|[CSV](plates/A_latency.csv)|
|B · L1–L6|Do the same means and SDs recur at FCz?|[PNG](plates/B_transposition.png)|[SVG](plates/B_transposition.svg) · [PDF](plates/B_transposition.pdf)|[CSV](plates/B_transposition.csv)|
|C · B4–B7|Can one digit-span model fit both F values?|[PNG](plates/C_span.png)|[SVG](plates/C_span.svg) · [PDF](plates/C_span.pdf)|[CSV](plates/C_span.csv)|
|D · E3|What can the interpolation count represent?|[PNG](plates/D_interpolation.png)|[SVG](plates/D_interpolation.svg) · [PDF](plates/D_interpolation.pdf)|[CSV](plates/D_interpolation.csv)|
|E · Q1|Do the two focal peak gaps differ?|[PNG](plates/E_covariance.png)|[SVG](plates/E_covariance.svg) · [PDF](plates/E_covariance.pdf)|[CSV](plates/E_covariance.csv)|
|F · Q2|How much reduction in the Pz target remains compatible with the table?|[PNG](plates/F_equivalence.png)|[SVG](plates/F_equivalence.svg) · [PDF](plates/F_equivalence.pdf)|[CSV](plates/F_equivalence.csv)|
|G · C3|Can the raw and adjusted probabilities describe the same test?|[PNG](plates/G_adjustment.png)|[SVG](plates/G_adjustment.svg) · [PDF](plates/G_adjustment.pdf)|[CSV](plates/G_adjustment.csv)|
|H · G2|Do the FCz standard traces agree across figures?|[PNG](plates/H_standard.png)|[SVG](plates/H_standard.svg) · [PDF](plates/H_standard.pdf)|[CSV](plates/H_standard.csv)|

## Source conflicts and uncertainty

**A and B.** The Pz target estimate changes from −15.93 ms in the Results to +37.13 ms in Table 3. The Pz standard also changes sign. The six Pz means and six SDs in the text exactly match the opposite group's FCz text values at printed precision. These observations [concern descriptive summaries](ERP_AUDIT.md). The reported U statistics and p labels differ by electrode. The [mean intervals](results/means.csv) on page A show sampling uncertainty under each source at nominal counts. They do not estimate which source is correct or reproduce the rank tests. The [source cells](data/erp.csv) retain their displayed precision.

**C.** For complete, untransformed digit-span scores under the classical pooled two-task analysis, the interaction determines the variance of the difference score. The sum-score variance then follows from the marginal variances. The upper row uses the printed interaction F, and the next row reverses the calculation using the group F. The [display envelopes](results/enclosures.csv) allow the rounding or truncation of the inputs, including the F used as an input. The labels on this page round their limits outward to two decimals. The reported group F of 23.88 lies beyond both intervals. That number is compatible with the forward-only result. The bars show arithmetic bounds. They carry no confidence level. See [statistical assumptions](STATISTICAL_NOTES.md) and the [integer score example](COUNTERREVIEW.md).

**D.** The [reported channel count](data/extra.csv) implies an upper limit of 3 on any average of counts in the same range. If 13 were the total over 53 children, the sample variance would be at most (3 × 13 − 13²/53)/52. A separate hypothetical frequency distribution gives a mean near 1.3 with the printed SD. It does not identify a correction. The original units, denominator and interpolation logs are needed. See [EEG processing](ERP_AUDIT.md).

## Sensitivity to statistical assumptions

**E.** Each axis independently varies the assumed correlation of the two focal peak amplitudes among the same children. The estimate is the FCz novel difference minus the Pz target difference, −2.293 µV. For each group with sample size n and SDs a and b, the variance contribution is (a² + b² − 2ρab)/n. The map shows unadjusted two-sided Welch p values on an 81 × 81 grid with step .025. An [independent base R check](analysis/verify_surface.R) projects two covariance matrices and verifies all [6,561 rows](verification/surface.txt). The dashed contour is interpolated. The endpoints ±1 represent limiting correlations. The numbered points lie on the [equal-correlation diagonal](results/contrast.csv), where the p values are about .223 and .00935. These are illustrative covariance scenarios conditional on Table 2 and complete pairs. Peaks measured after waveform subtraction require a [separate analysis](ALL_OBSERVED.md).

**F.** A symmetric equivalence region must strictly contain the entire 90% Welch interval for both one-sided tests to pass at .05. Its required half-width must therefore exceed the larger absolute endpoint. This infimum exceeds 4 µV under all three [count scenarios](results/equivalence.csv), including the conservative calculation allowing for reporting precision. The [second review](SECOND_REVIEW.md) discusses why the target mean and its clinical interpretation still need independent support.

**G.** A printed value p at three decimals is enclosed by [p − .0005, p + .001] when either nearest rounding or positive truncation is possible. The upper limit for .001 is .002, below the lower limit .0035 for .004. Standard unweighted Benjamini–Hochberg adjustment can only retain or raise a given raw p. The caption does not identify the sample. The [isolated marks](VISIBLE.md) in the plot make that question consequential. If the labels refer to the same test, the .016 caption can fit the displayed r and raw p in the example shown. These hypothetical assumptions leave the actual testing family and analysis sample open. See the [reported labels](data/correlations.csv), [countermodels](COUNTERREVIEW.md) and [mathematical implication](PROOF_STATUS.md).

## Checking the figures

**H.** The [graphical measurements](verification/waveforms.txt) compare the FCz standard inferred from two main figures with the directly plotted supplementary standard, at matched times. Each horizontal segment connects the two errors for one time column. The square compares like colors and the circle exchanges the supplementary color. Time labels index readable columns and have irregular spacing. Here errors use voltages rounded to .01 µV in the log. They can differ by up to .01 µV from calculations on unrounded readings. The red median for the printed mapping is .67 µV in the chart data and .68 µV before rounding the input voltages. The CSV also preserves the voltage limits and uncovered gaps from that log.

The legend matching the other color has smaller median error in both groups. Only 13 of 234 red and 11 of 234 blue columns qualify under the base settings. Adjacent pixels are dependent. A discrepancy could reflect differences in plotting, participants, subtraction or weighting. These readings do not establish a swap in the EEG or provide a way to reassign group labels. See the [waveform methods and alignment checks](WAVEFORMS.md).

## Regeneration

The [plot generator](analysis/atlas.py) reads the aggregate data, numerical results and stored waveform log. After setting up the [pinned environment](REPRODUCIBILITY.md), run `python -B analysis/atlas.py` from the repository root in a working copy. It writes the chart tables, 6600 × 4320 pixel PNGs at 600 dpi, individual vector SVGs and PDFs, and the combined eight-page PDF. Each vector PDF contains selectable text. The SVGs use outlined lettering with a title and description. Fixed SVG identifiers and omitted timestamps support byte comparison in the tested environment. Source validation of the waveform log requires the external versioned article PDF and supplementary file.
