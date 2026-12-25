# EEG measurement and contrasts

## What was measured

Each child contributes repeated measurements across sites and stimuli. Two ears supply bilateral input. Electrodes, ears and repeated trials are not independent replications of a group. The participant is the sampling unit.

Methods pp. 10–12 describe two randomized blocks of about 200 trials. The paper says each condition starts with ten standards. The event file would establish the block boundaries. A standard pair precedes each target or novel sound. At 70/15/15%, approximately 280 standards (1 kHz), 60 targets (2 kHz) and 60 environmental novelties are expected across blocks. The supplement's Figure 1S diagram and caption specify 75/15/15%, totaling 105%. The introductory example on p. 2 is generic. Sounds lasted 200 ms with 10 ms ramps and 800–1000 ms inter-stimulus intervals, at 65 dB SPL. The description includes 60 distinct environmental sounds and a once-per-block restriction. Only the event file could show actual repetition, counts and timing. Children responded to targets with the dominant hand after training. Rare events share frequency of occurrence, while acoustic content, novelty, relevance and action differ.

## Acquisition and preprocessing order

1. Page 11 names Micromed SD 64, a 32-electrode array, the 10–20 system, impedance below 5 kΩ, 1024 Hz sampling and EGI Net Amps 300. How the two systems connect needs a hardware record. Thirty named scalp sites are Fp1, Fp2, F7, F3, Fz, F4, F8, FT7, FC3, FCz, FC4, FT8, T7, C3, Cz, C4, T8, TP7, CP3, CPz, CP4, TP8, P7, P3, Pz, P4, P8, O1, Oz, O2. Right earlobe A2 was reference and left A1 ground. Counting those two yields 32 contacts. They play different roles from scalp measurements.
2. MATLAB R2022b and EEGLAB 14.0.0. Remove P7 and P8 near the processor and coil in both groups, downsample to 500 Hz, average-reference 28 electrodes, FIR 0.1–30 Hz. Thirty named sites minus two reconciles the reference count. Wording about retaining the original sampling rate leaves the filter input rate worth verifying.
3. Reject sections over 200 µV, inspect visually and identify ocular and muscular components via runica, topographies, spectra and time courses. Reported eye removals NH 2.16 (.36), CI 2.12 (.33), t(51) = .43, p = .672, d = .12, interval [−.15,.23]. Nominal pooled t is approximately .42. If there is one integer per NH child, 28 times the entire rounding/truncation envelope [2.155,2.17] contains no integer total. Averaging over blocks or another denominator could resolve this.
4. Epoch −200 to 800 ms, baseline −200 to 0. A further Infomax/ADJUST ICA step on epochs targeted CI transients using location, synchrony and amplitude. Zero to two component removals are mentioned. Spherical interpolation is described with mean 13 electrodes, SD .89, range 0–3 in both publisher versions and PMC. A common count cannot have that mean. A [possible decimal explanation](COUNTERREVIEW.md) remains hypothetical.
5. ERPLAB rejection beyond ±120 µV. Accepted trials NH 93.55% (5.05), CI 94.43% (3.94), NH-minus-CI pooled t ≈ −.701, p ≈ .486, |d| ≈ .193, in line with p. 11 and a raw percentage-point interval near [−3.40,1.64]. Per-condition retained counts and a minimum trials rule were not located.

The [two-block example](analysis/ocular.py) shows how fractional values could reconcile every printed ocular summary. Hypothetical frequencies of per-child two-block averages of 2, 2.5 and 3 removals are 23, 1, 4 for NH and 22, 0, 3 for CI. With a mean over two blocks for each child, these give NH 2.1607 (.3614), CI 2.12 (.3317), pooled t(51) = .4255, two-sided p = .67225, d = .1171 and a 95% raw interval [−.1514, .2328]. The [calculation](verification/ocular.txt) establishes arithmetic feasibility. The report does not specify separate ICA runs per block.

If the 28 scalp channels alone enter a common-average reference, their voltages then sum to zero at each sample. Their rank is at most 27 before ICA. Removing independent components can reduce it further before a second ICA. Check the retained rank and any dimension reduction at each step. This algebra alone does not diagnose an ICA error.

Residual device-locked activity could enter averages through retained channels and the reference. Removal of activity correlated with the stimulus might also attenuate neural signal. Similar reported trial retention and similar ocular-component means do not measure either effect. Needed checks include raw and processed spectra by group, residual implant-locked components, ICA rank and weights, interpolation maps, exclusion logs, alternative references and processing with and without the suspect components. The [artifact-validation literature](https://pubmed.ncbi.nlm.nih.gov/24946164/) motivates checking signal retention. This audit cannot diagnose actual contamination.

## Endpoint construction

Page 4 calls the analysis prespecified. Page 11 cites both prior studies (27 and 32) and visual inspection of these grand averages for site selection. The [registration](REGISTRATION.md) postdates study completion and journal receipt. We found no earlier dated plan fixing these site and peak choices. Automatic local peaks in 350–650 ms are summarized by **mean voltage within ±10 ms of a local maximum**. This differs from voltage at a single sample and from a fixed-window mean. Difference waves subtract the standard trace from novel at FCz and target at Pz. Peak picking after subtraction is nonlinear. The separately measured NH FCz means differ by 8.53 µV, whereas the difference wave mean is 14.75. A different peak time or subset can change this. Figure 4a's grand-average excursion around 12 µV need not equal either quantity.

Early FCz N1 uses 150–250 ms, P2 uses 250–350 ms, and the amplitude is P2 minus N1. The supplement flags poor N1 separation, especially in NH. Its early comparison uses standards. The [waveform comparison](WAVEFORMS.md) finds a possible color discrepancy between the standard inferred from the main figures and the one plotted in Figure 2s. Its cause is unknown. See [early checks](STATISTICAL_NOTES.md).

## Amplitude, Table 2 on p. 4

Each group column is a separate cell, mean (SD) in µV. NH n = 28 and CI n = 25 are **header counts**. Site tests suggest fewer cases. Δ uses displayed means. The last column compares the printed and plotted evidence.

|Site|Stimulus|CI|NH|Δ|Table p|Check|
|---|---|---:|---:|---:|---:|---|
|FCz|Novel|6.40 (4.93)|10.55 (4.40)|−4.15|<.001|Text .003. Figures 2a and 3a support direction|
|FCz|Target|3.56 (3.40)|2.80 (3.89)|+.76|.463|Text p agrees, 2a similar|
|FCz|Standard|2.61 (1.59)|2.02 (1.79)|+.59|.221|Text p agrees, 2a approximate|
|Pz|Novel|8.861 (4.44)|8.468 (5.28)|+.393|.774|Text p agrees. Figure 2c reverses ordering|
|Pz|Target|9.509 (4.46)|11.366 (5.28)|−1.857|.163|Text and 3b show no detected gap. Figure 2c near 3 µV|
|Pz|Standard|2.594 (1.49)|2.134 (1.75)|+.460|.315|Text p agrees, 2c approximate|

[Printed pairwise estimates, intervals and SEs](data/sites.csv) retain the paper's NH-minus-CI sign. [Figure calibration](FIGURES.md) addresses axes, timing and graphical uncertainty. All six rounded means allow the stated prose contrasts under nearest rounding. That result does not validate the intervals or the p annotations.

## Latency, Table 3 on p. 7

Each group column is a separate cell, mean (SD) in ms, n = 25 CI and 28 NH in every printed row. The caption mentions only FCz but the body includes Pz. Δ is CI minus NH.

|Site|Stimulus|CI|NH|Δ table|Δ p. 5|U|p|
|---|---|---:|---:|---:|---:|---:|---:|
|FCz|Novel|501.80 (67.27)|492.07 (48.19)|+9.73|+9.73|297|.345|
|FCz|Target|502.72 (65.58)|486.79 (70.82)|+15.93|+15.93|305.5|.428|
|FCz|Standard|464.32 (79.58)|415.81 (63.68)|+48.51|+48.51|224.5|.025|
|Pz|Novel|532.16 (83.97)|547.11 (88.8)|−14.95|−9.73|318|.569|
|Pz|Target|554.72 (65.04)|517.59 (65.80)|+37.13|−15.93|250|.075|
|Pz|Standard|422.72 (42.66)|404.50 (26.07)|+18.22|−48.51|245.5|.063|

Table 3 contains rows for both electrodes although its caption mentions only FCz. All six Pz means **and** six SDs in prose equal the corresponding FCz entries with groups exchanged. The U and p values remain site specific. Figures 2b and 2d agree with the table to about 3 ms and only FCz standard carries a star. Confidence is greater in the table as a reading of the display. The table and graph may share input. Neither establishes the actual peak records.

The [sampling-grid diagnostic](results/grid.csv) assumes exactly one unmodified peak at a zero-aligned 2 ms sample per child. At nominal counts four table means miss that grid under nearest rounding (CI FCz novel, NH FCz standard, NH Pz novel and target). Another n, averaging, resampling or sub-sample interpolation could explain this. Some colored marks also exceed the search window. These diagnostics call for the original peak routine.

For the Pz target, a Welch interval based on Table 3 is [0.99, 73.27] ms, p = .04425, versus [−53.75, 21.89] from prose, p = .401. The secondary table result becomes .133 under four-test Holm. A Mann–Whitney test addresses ranks and reports .075. These tests can legitimately differ. A latency delay cannot be settled from these sources.

## Model hierarchy

The methods specify group × site × stimulus for amplitude, Mauchly and multivariate criteria. We located no numeric joint site terms, Pillai table, Mauchly statistic or exact prespecified focal contrast. The two site-wise models report between-group df 48 and 50, suggesting 50 and 52 cases if complete across stimuli at each site with two groups and no covariates. The difference waves are separate tests with explicit supplementary counts, including a Pz df conflict. [Identities](STATISTICAL_NOTES.md) and [covariance witnesses](COUNTERREVIEW.md) assess them separately. A missing result has no assigned p value. The [second review](SECOND_REVIEW.md) distinguishes the paired peak contrasts, the four-peak comparison, difference waves and within-child rank tests.
