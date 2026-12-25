# Do the ERP plots agree about the standard response?

**The two main plots agree closely on how far apart the novel and target responses are. A separate comparison raises a question about the group colors.** At FCz, the standard response implied by the main figures tracks the opposite color in supplementary Figure 2s more closely at the times we can read. All three legends assign red to normal hearing (NH) and blue to cochlear implant use (CI). A difference in the legends, inputs to subtraction, participants, weighting or processing could affect this comparison. The plots alone cannot locate the cause.

This is an exploratory graphical check of [Figures 3 and 4, pp. 6–7](https://pmc-oa-opendata.s3.amazonaws.com/PMC12569192.1/PMC12569192.1.pdf) and [supplementary Figure 2s](https://pmc-oa-opendata.s3.amazonaws.com/PMC12569192.1/41598_2025_24476_MOESM1_ESM.docx). It concerns waveforms averaged across a group at matched times. The [individual peak measurements](ERP_AUDIT.md) answer a different question.

## A check within the main article

At one electrode, time and group, let N, T and S denote the average voltage for novel, target and standard stimuli. Figure 3 shows N and T. Figure 4 labels both N − S and T − S, although the statistical methods on p. 12 focus on one of these differences at each site. With the same underlying waveforms and averaging weights, subtracting a common standard preserves the signed separation.

    N − T = (N − S) − (T − S)

We measured the **magnitude** of the separation between the two traces of each color. This avoids assigning a single fragment of a dashed trace to one condition. It cannot detect exchanges of novel and target labels. These are the primary graphical settings over the stated P3 window of 350–650 ms.

|Site and color|Readable Figure 4 columns / total|Median absolute discrepancy, µV|Largest, µV|
|---|---:|---:|---:|
|FCz red|51 / 280|0.08|0.29|
|FCz blue|35 / 280|0.04|0.18|
|Pz red|18 / 263|0.17|0.54|
|Pz blue|34 / 263|0.10|0.36|

At FCz around 500 ms, red novel and target read about +6.7 and −2.9 µV. Their respective differences from standard read +12.4 and +2.8 µV. Both pairs imply a standard near −5.7 µV. This explains how a negative target trace can yield a positive difference. The supplement ends at 400 ms, so it offers no direct check at 500 ms.

For two nearby Pz red columns around 387–388 ms the separation ranges from the line widths and vertical scales do not overlap. Using local time ticks, one of those columns has overlapping ranges and the other is unreadable. Both scales give small typical discrepancies. The screen only covers visible parts of the curves.

## A check against the supplementary standard

Figure 2s shows the FCz standard directly. To compare it with the main plots we used both traces, which makes the calculation invariant to exchanging novel and target.

    Implied S = [N + T − (N − S) − (T − S)] / 2

The check runs from 150 ms, the start of the N1 window, through 400 ms, the end of the supplementary plot. A comparison requires two resolved main traces of the chosen color in each figure and both supplementary colors at the same time. The errors are absolute differences between the implied and drawn standards.

|Main color|Readable columns / total|Median error with printed color, µV|Median error with opposite color, µV|
|---|---:|---:|---:|
|Red|13 / 234|0.68|0.03|
|Blue|11 / 234|0.31|0.05|

For example, around 335 ms the two red main traces together imply −1.08 µV. Figure 2s shows red near −0.35 and blue near −1.12 µV. Across the sensitivity settings the opposite color has smaller median and mean absolute errors in every readable comparison of the two mappings. Some settings leave only one usable column or none. The base settings leave 9 of 13 red and 4 of 11 blue columns with disjoint voltage ranges for the printed colors, versus zero for the opposite colors.

We also shifted each of the three graphics independently by −2, −1, 0, 1 or 2 horizontal pixels at the base settings. All 125 combinations favored the opposite color by both metrics for both groups. Median absolute errors ranged from 0.45 to 0.81 µV for main red with the printed mapping and 0.01 to 0.13 with the colors exchanged. For main blue the ranges were 0.27 to 0.40 and 0.03 to 0.10 µV. The number and location of readable columns changed with each alignment.

**The most direct comparison is near 366 ms.** This is the only column at the base settings where every line in all three panels is resolved for both groups at once. Main figures 3a and 4a imply red −0.44 and blue +0.13 µV. The supplement shows red +0.09 and blue −0.46 µV. Comparing red minus blue cancels each panel’s voltage origin.

|Source near 366 ms|Red minus blue, µV|Range from ink and vertical calibration, µV|
|---|---:|---:|
|Main figures, implied standard|−0.57|−1.14 to −0.01|
|Supplement, plotted standard|+0.56|+0.51 to +0.61|

The ranges remain disjoint with local time calibration and at the lower main color threshold wherever all traces resolve. The higher threshold leaves no jointly readable columns. The near-366 ms result is a local observation. Adjacent pixels provide no independent replications, and the sensitivity ranges have no sampling interpretation.

## Implications and limits

A color reversal confined to the supplementary graphic could leave the numerical tests untouched. A group mismatch in subtraction could affect the difference waves. A change in the group averages or standard definition could break the algebraic link between panels. The supplement gives 27 NH cases for the FCz difference in Table 4, while the early t test has 51 residual degrees of freedom. Neither identifies the contributors to each plotted waveform. The overlap with the P3 window is only 350–400 ms. We cannot infer a group swap in the underlying EEG, correct a table or extrapolate this discrepancy to the later peak.

The most useful checks are the group-labeled arrays entering Figures 3a, 4a and 2s, their time vectors, case counts, weights, the specific standard trials used in each subtraction and the code mapping arrays to colors. The early result and the additional evidence from the difference waves merit separate verification. The raw FCz novelty comparison does not require subtracting the standard.

## Replay and measurement choices

Run `python -B analysis/waveforms.py /path/to/aws.pdf /path/to/supplement.docx`. The [script](analysis/waveforms.py) reuses the archive hashes, extraction and [main-panel calibration](FIGURES.md). The [log](verification/waveforms.txt) includes sensitivity settings and column counts. These settings are post hoc.

- Each original Figure 4 column in the chosen window maps to the nearest Figure 3 column by the 0 and 600 ms ticks. An alternative interpolates between successive ticks at 0, 200, 400 and 600 ms and extends the last slope through 650 ms. For 2s, x = 495 and 970 anchor 0 and 400 ms, y = 344.5 and 165.5 anchor 0 and +2 µV. Coordinates start at zero in the upper left. The joint comparison uses x = 948, 554 and 930 in 3a, 4a and 2s.
- Red or blue must exceed both other channels by more than 90 in the main images and 30 in the thinner supplementary traces. Main sensitivity thresholds are 60 and 120, supplementary 15 and 45. In each main column bridge one-pixel gaps, discard singleton runs and require exactly two runs with nearest edges at least six pixels apart, also trying ten. For the supplement require each color to span at most ten pixels vertically. Use median rows as centers.
- For a sensitivity range let centers vary across the retained ink and move each vertical tick anchor up to two pixels independently. Use the same scale within a panel. For red minus blue, subtract pixel positions first and divide by the shared pixels per µV. No time shift was optimized. Changes of time calibration can alter which columns qualify.
- Dashes, compression, missing ink, unequal scales, crossings, selection of readable fragments and unreported plotting choices all limit precision. Overlap is a consistency check for a particular reading. Disjoint ranges flag sensitivity under stated assumptions. Neither result establishes what was measured in individual children.
