# What the five figures show

The clearest discrepancy is in **Figure 2c**. Its Pz target means are close to 3 µV in both groups. Table 2 gives 9.509 and 11.366 µV. The plotted group ordering also reverses for both target and novel stimuli. **Figure 2d** supports the Pz latency entries in Table 3 over those in the Results prose. The figures and tables share a source and cannot independently establish the underlying values.

## Source and reproduction

I inspected the embedded graphics on pp. 3, 5, 6, 7 and 8 of the [PMC version 1 PDF](https://pmc-oa-opendata.s3.amazonaws.com/PMC12569192.1/PMC12569192.1.pdf), alongside the [publisher article](https://www.nature.com/articles/s41598-025-24476-9). Run `python analysis/figcheck.py /path/to/PMC12569192.1.pdf` with NumPy, Pillow and Poppler's `pdfimages`. The script checks the PDF hash before extracting its five JPEGs in a temporary directory. It emits aggregate diagnostics only. The saved run is in `verification/figures.txt`. Numerical precision there aids replay. The graph readings below are deliberately rounded.

## Figure 1, p. 3

**Panel a.** Black centers for forward digit span read about 9.1 in CI and 11.8 in NH, close to Table 1. The three stars refer to the forward comparison.

**Panel b.** The label reports r = .553 and p = .016. The caption describes .016 as FDR-adjusted. The CI result on p. 5 gives p = .004 and adjusted p = .001 and points to Figure 5. The panel does not explicitly identify its sample. In the right half of the 2008 × 969 graphic, 39 isolated blue regions had dot-like areas of 100–165 pixels under each of three thresholds. The check uses eight-neighbor connectivity, red below 100 and blue exceeding both red and green by more than 80, 100 or 120. Overlap and the fitted line absorb other marks. This count cannot identify the sample size. It exceeds the 25 marks expected for one plotted observation per CI child.

The printed line rises about **0.53 µV per score unit**. If the line were ordinary least squares with an intercept on the same raw CI observations as the reported Pearson r and Table 1 and 2 SDs, its slope would equal r × SD(y)/SD(x) = .553 × 4.46/1.91 ≈ **1.29**. Subset changes, a different fit, or a different plotted population could change that comparison. The plot alone cannot distinguish them.

## Figure 2, p. 5

Each pair is **CI / NH**. The order along the x-axis is standard, target, novel. Black markers are identified as means in the caption.

|Panel and measure|Standard|Target|Novel|
|---|---:|---:|---:|
|2a FCz amplitude, µV|2.6 / 2.3|3.4 / 3.1|6.2 / 10.3|
|Table 2 FCz|2.61 / 2.02|3.56 / 2.80|6.40 / 10.55|
|2c Pz amplitude, µV|2.6 / 2.3|3.2 / 2.9|6.4 / 10.5|
|Table 2 Pz|2.594 / 2.134|9.509 / 11.366|8.861 / 8.468|
|2b FCz latency, ms|464 / 416|503 / 487|502 / 492|
|Table 3 FCz|464.32 / 415.81|502.72 / 486.79|501.80 / 492.07|
|2d Pz latency, ms|422 / 404|557 / 520|535 / 550|
|Table 3 Pz|422.72 / 404.50|554.72 / 517.59|532.16 / 547.11|

- The six matched positions in 2a and 2c differ by at most 0.22 µV after separate calibration. This establishes resemblance without identifying its cause. The 2a readings differ from Table 2 by at most 0.32 µV. Panel 2a marks novel with three stars, consistent with the table's p < .001. The p. 4 text gives .003.
- Panel 2b marks standard with one star. Panel 2d has no star. Each latency marker lies within 3 ms of Table 3. In contrast, the Pz Results on p. 5 reuse the FCz summaries in the opposite group order.
- A conservative screen found group-colored ink above 660 ms in one of six violin strips in 2b and four in 2d. The screen requires more than 20 colored pixels per strip. This goes beyond the stated 350–650 ms search window. Verify the peak-search settings and plotted variable before inferring a processing error.

## Figures 3 and 4, pp. 6–7

Red indicates NH and blue CI. Timings and voltages below are approximate local excursions in the displayed averages. Positive voltages point up.

|Panel|Displayed feature|NH|CI|
|---|---|---|---|
|3a FCz|Novel, dashed|+7.8 µV around 535 ms|+2.9 µV around 565 ms|
|3a FCz|Target, dotted|−6.6 µV around 455 ms|Near −2 µV across parts of 400–490 ms|
|3b Pz|Target, dotted|+9.4 µV around 530 ms|+6.4 µV around 525 ms|
|4a FCz|Novel minus standard, solid|+12.3 µV around 505 ms|+5.1 µV around 555 ms|
|4a FCz|Target minus standard, dashed|+2.8 µV around 525 ms|+2.7 µV around 550 ms|
|4b Pz|Target minus standard, dashed|+8.5 µV around 550 ms|Overlapping blue traces around +5 µV at 565–635 ms|

The 4a novel peaks agree approximately with the caption. The 3a target trough and the 4a positive target difference occur at different times and on different scales of comparison. Figure 3 omits the standard trace, precluding direct subtraction. Component overlap prevents a reliable separate CI target peak in 4b. Scalp-map columns lack explicit time or condition keys. A peak of an averaged waveform need not equal the mean of individually selected peaks. Subtraction before peak selection also need not yield a difference of separately selected peaks.

### Cross-check against the supplementary standard

The [matched-time analysis](WAVEFORMS.md) tests a different question from the peak readings above. For visible pairs of one color, the novel–target separation is similar before and after standard subtraction. At FCz the implied standard is closer to the opposite supplementary color in the sparse readable columns. The only jointly readable base column is near 366 ms. Different inputs or plotting choices could break this comparison.

## Figure 5, p. 8

**Panel a.** Black centers read about 67% for CI and 84% for NH. The caption gives rough values of 65% and 85%. **Panels b and c.** One upward fitted line spans both groups in each panel, about 0.15 and 0.16 µV per percentage point, respectively. The plotted r labels are .368 and .4. The caption calls .025 and .0125 FDR p values. Neither the slopes nor the visible separation establishes within-group relationships, a correlation type, or an adjustment procedure.

## Calibration and limits

The original 2008-pixel-wide JPEGs have heights 969, 1153, 1228, 1061 and 1140 pixels. The origin is the top left, x increases rightward and y downward. Separate straight-line calibrations use labeled ticks. For 2a, y = 110.5 and 449.4 represent 20 and 0 µV. For 2c the same values occur at 665 and 983.5. For 2b, y = 81.5 and 474.5 represent 700 and 400 ms. For 2d they occur at 625.1 and 1014.5. The script includes intermediate ticks. It locates the largest dark component in each small marker window at RGB upper bounds 45, 65 and 90. Varying the centroid and tick origin by two pixels each gives a sensitivity scale of about ±0.25 µV or ±3 ms. The intervals in the log are graphical sensitivity checks.

For the waveforms, x anchors at 0 and 600 ms are (449,1266) in Figure 3, (212,772) in 4a and (1259,1786) in 4b. Vertical calibration uses the horizontal axis and +12 µV tick. The green boundaries read roughly 350–660 ms. Within visually selected bands the script uses column medians of colored ink and reports the center of positions within 0.25 µV of a local extreme across hue thresholds. Dashed segments, crossing lines and uneven ticks warrant caution on the order of 10–30 ms and several tenths of a µV, more where traces overlap. For printed fit lines, the script fits column medians of line ink after rejecting large deviations. The saved readings contain no subject coordinates. Original plotting inputs and model output are needed to verify the plotted samples, transformations and annotations.
