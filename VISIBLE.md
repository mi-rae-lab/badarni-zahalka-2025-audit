# What the scatterplots show within each color

The [article PDF](https://pmc-oa-opendata.s3.amazonaws.com/PMC12569192.1/PMC12569192.1.pdf) plots both groups together in Figure 5 (p. 8). The two panels tell different visual stories. For **FCz novelty amplitude (5b)**, the positive association is apparent when the colors are pooled. The isolated marks within each color show little linear or rank association. For **Pz target amplitude (5c)**, an upward trend is visible within each color across the chosen filters. A pooled speech association therefore calls for separate checks for each component. The graphic alone cannot establish either population association.

## Geometric sensitivity estimates

Counts refer to **isolated printed marks**. Each row uses one panel independently. The main coefficients describe pixel centroids under the central filter. Ranges show variation over color and shape filters. These are graphical diagnostics with no sampling interpretation.

|Panel and color|Marks, main (range)|Pearson, main (range)|Spearman, main (range)|
|---|---:|---:|---:|
|5b CI blue|22 (21–22)|−.060 (−.070 to −.060)|.013 (.013 to .020)|
|5b NH red|26 (24–26)|.041 (.032 to .042)|.025 (.012 to .025)|
|5b pooled|48 (45–48)|.297 (.290 to .297)|.326 (.326 to .336)|
|5c CI blue|25 (22–25)|.392 (.390 to .393)|.327 (.327 to .336)|
|5c NH red|23 (21–24)|.390 (.388 to .434)|.438 (.427 to .486)|
|5c pooled|48 (43–49)|.353 (.314 to .354)|.360 (.322 to .369)|
|1b blue, population unclear|39 (39–39)|.225 (.224 to .225)|.277 (.274 to .277)|

In panel 5b, leaving out one selected mark at a time produced rank correlations from −.115 to .096 among blue marks and −.069 to .088 among red marks. In 5c the corresponding ranges were .241 to .391 and .364 to .546. On p. 3, Figure 1b uses one color and its fitted line touches some marks. Its 39 isolated shapes exceed the CI cohort size. There is no basis here to label that subset CI-only or to equate it with the sample behind the authors' correlation.

## How to replay the check

Run `python analysis/visible.py /path/to/PMC12569192.1.pdf` alongside `analysis/figcheck.py`. The latter supplies the hash check, temporary JPEG extraction and eight-neighbor connected components. The saved aggregate log is `verification/visible.txt`. Each panel is cropped to its own plotting area. The procedure neither links panels nor saves centroid coordinates.

1. Require the dominant color channel to exceed both others by more than 100 on the 0–255 scale. Repeat at 80 and 120. For 1b also require red below 100. Figure 5 uses blue for CI and red for NH.
2. For 5b and 5c keep isolated components of area 60–140 pixels, width 8–14 and height 8–15. Repeat with stricter limits of 70–125, 9–13, 9–14 and broader limits of 40–140, 7–14, 6–15. The taller ovals in 1b use 100–165, 8–14, 14–21. Leave joined shapes unsplit.
3. Use the horizontal and upward vertical centroid dimensions. Both axes are linear, so converting to physical units would leave the correlations unchanged. Compute Pearson on these dimensions and Spearman on midranks. For rank ties, group x positions within two pixels of each block's leftmost position. This is small relative to about 16.5 pixels per percentage point in Figure 5 and 39 pixels per score unit in Figure 1. The log also gives results using exact pixel-centroid ties only.
4. Recalculate after omitting each central-filter mark in turn and retain only the aggregate extrema. No probability tests are applied.

Overprinting, JPEG color bleed, intersections with fitted lines, and density-dependent exclusions can change which marks survive. Perfectly overlapping marks may look like one. A count matching a cohort size does not verify complete coverage. The filter ranges omit uncertainty from invisible marks, sample selection, and the original fitting procedure. Resolving the substantive question requires author-supplied paired analysis counts and within-group estimates, ideally with a group-adjusted analysis and a group-by-amplitude interaction.
