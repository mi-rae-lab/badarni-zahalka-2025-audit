# Reader A | Independent extraction of published aggregates

## Source record

The source is Badarni-Zahalka et al., Scientific Reports 15, 37563 (28 October 2025), DOI 10.1038/s41598-025-24476-9. The main locators below follow printed pages 1–15. I used the [publisher's HTML](https://www.nature.com/articles/s41598-025-24476-9) and [publisher PDF text](https://www.nature.com/articles/s41598-025-24476-9.pdf). For visual checks I rendered pp. 1–12 of the [PMC archive PDF, version 1](https://pmc-oa-opendata.s3.amazonaws.com/PMC12569192.1/PMC12569192.1.pdf), SHA-256 8d3166f56aa48e0418baf1f8b54a0df89abf70b6a92ce9937d044ce5c34b1a7a. The direct journal PDF download failed with HTTP 503 and the PubMed and PMC landing pages returned browser checks. I do not attest to byte identity across hosts.

I verified the [linked supplementary DOCX](https://pmc-oa-opendata.s3.amazonaws.com/PMC12569192.1/41598_2025_24476_MOESM1_ESM.docx) in [PMC XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC12569192.1/PMC12569192.1.xml), SHA-256 of DOCX 06a39dbfeadc29183512fe52ba591a83bb21c06072a4ed45b3b34b2f022fc51a. Supplement page references are local LibreOffice pagination with revisions visible, so table and figure names are the primary locators. I read aggregate results and legends only. No participant rows were transcribed. Results below are the authors' statistics, preserving conflicting versions. M (SD) denotes the reported mean and standard deviation. NH is normal hearing, CI denotes implant users. Intervals are 95% unless flagged otherwise. No effective n is assigned where only nominal sample sizes or degrees of freedom are given.

## Design, measurement and analysis

- Abstract p. 1, questions p. 2, study population pp. 9–10. Cross-sectional cohort comparison in Jerusalem. Of 56 recruits, three CI exclusions involved two technical issues and one cochlear anomaly. Final N = 53 (94.6%), CI 25 prelingually deaf children with early bilateral implants, NH 28 age- and sex-matched controls. Overall age 9.56 (1.86), range 7.04–13.26 y. G*Power 3.1 planning used f = .39, α = .05 and 80% power. Selection required implantation before 3.5 y, aided bilateral thresholds 20–30 dB HL, quiet word recognition >75%, oral communication, regular device use, mainstream schooling and medium/high SES. NH unaided thresholds ≤20 dB HL. Implantation simultaneous in 22 and sequential in three. First and second implantation ages 1.44 (.72) and 1.57 (.72) y. Manufacturer totals 18, 6 and 1 for Cochlear, MED-EL and Advanced Bionics. Ethics approval HMO-0881-20 and written guardian consent.
- Outcome measures p. 10. WISC-IV vocabulary and block design estimate IQ. Forward span is the short-term memory measure and backward span assesses working memory. Arabic or Hebrew MELE sentences, 65 dB SPL, SNR 0 dB, 1 m frontal speaker. Word and morpheme credits are 2 and 1. The listening pilot had five children per group.
- Task p. 10. Two randomized blocks of about 200 stimuli each. Standard 1000 Hz 70%, target 2000 Hz 15%, novel environmental sounds 15% from a set of 60. Intensity 65 dB SPL, duration 200 ms, rise/fall 10 ms, gap 800–1000 ms. Ten standards start a sequence and at least two precede either rare sound. Press for targets only. RT on correct trials 100–1200 ms. The accuracy definition mentions correct rejections alongside hits while referring to total targets as denominator. Supplement Fig. 1S p. 1, both legend and caption, instead give 75/15/15. The introduction p. 2 describes the conventional paradigm with approximate proportions 80/10/10.
- Electrophysiology p. 11. Reported 32 scalp sites, 30 names listed plus right ear reference and left ear ground. P7/P8 removed in both groups and 28-channel average reference used. Acquisition 1024 Hz, resampled 500 Hz, FIR .1–30 Hz, epochs −200 to 800 ms, baseline −200 to 0 ms. Artifact steps include 200 µV threshold, inspection, runica, Infomax/ADJUST and ±120 µV trial rejection. Interpolated channels stated as 13 (.89), range 0–3. Eye components removed NH 2.16 ± .36, CI 2.12 ± .33, t(51) = .43, p = .672, d = .12, interval [−.15, .23]. Accepted trials NH 93.55 ± 5.05%, CI 94.43 ± 3.94%, t(51) = −.70, p = .486, d = .19, interval [−3.40, 1.64].
- EEG analysis p. 11 and statistical analysis p. 12. FCz frontocentral novel P3, Pz midline parietal target P3. Both sites assessed on three stimulus types. Site choice used prior literature and inspection of the grand mean. Automated local maxima at 350–650 ms, amplitude averaged over ±10 ms around the peak. Difference waves defined on waveforms as FCz novel minus standard and Pz target minus standard. The peak extraction details for these contrasts are incomplete. Earlier FCz N1 window 150–250 ms, P2 250–350 ms, peak-to-peak amplitude P2 minus N1.
- Statistics pp. 11–12. SPSS 29, two-sided .05, outliers beyond 1.5 IQR flagged at about 1%, missing <1%, disposition by analysis unclear. Shapiro–Wilk and Q–Q screening with log10 and Yeo–Johnson attempts. Non-normal variables listed as age, implantation age, speech in noise, accuracy and standard latency at both sites. Age still receives a t test. Amplitude model describes within-person site × stimulus and between-person group, multivariate Pillai and Wilks tests and Mauchly sphericity check, then pairwise contrasts. Reported main results are per site. Between-group latency tests use Mann–Whitney U, within-group latency tests Friedman. The methods give ηp² = χ²/(χ² + n − 1) and also specify r for U, d for t and ηp² for ANOVA. Difference waves and early components use independent t tests. Pearson correlations for RT, span and implant duration, Spearman for age, implantation age, speech and accuracy. FDR applies across target Pz and novel FCz amplitudes and latencies, with no named algorithm or complete p-value families. No other multiple-test adjustment is specified in this section.

## Demographics and behavior

Main Results p. 2, demographic paragraph. Group data here follow CI then NH. There are no separate per-outcome ns in these paragraphs.

|Variable|CI|NH|Test|p|
|---|---|---|---|---|
|Age, years|9.79 (1.81)|9.19 (1.8)|t(51) = 1.24|.22|
|Female/male|9/16|10/18|χ²(1) = .26|.610|
|Hebrew/Arabic|7/18|10/18|χ²(1) = .32|.574|
|Medium/high SES|14/11|12/16|χ²(1) = .73|.392|
|IQ estimate|119.00 (25.21)|125.00 (21.94)|t(51) = .93|.359|

Speech p. 2. CI and NH mean ranks 13.38 and 39.16, U = 9.500, p < .001. Fig. 5a p. 8 caption gives approximate CI 65%, NH 85%, no exact group means or SDs. RT p. 3. CI .73 (.11) s versus NH .67 (.12) s, difference 63 ms, SE .033, t(51) = 1.913, p = .061, d = .54, interval [−.003, .129]. Its placement adjacent to d leaves the estimand unclear, though its center fits seconds. Accuracy p. 3. CI and NH mean ranks 25.78 and 28.09, U = 319.500, p = .569.

Span pp. 2–3 and Table 1 p. 3, mixed ANOVA, all df 1,51. Table differences use CI minus NH. Two malformed table p cells display “< 0 0.001” for group and forward span. Both are <.001 in the text.

|Table 1 row|CI|NH|F|p in text|ηp² table|Table difference [interval]|
|---|---|---|---|---|---|---|
|Task|—|—|5.76|.020|.10|—|
|Group|—|—|23.88|<.001|.31|—|
|Task × group|—|—|10.66|.002|.17|—|
|Forward|9.08 (1.91)|11.75 (2.05)|23.88|<.001|.31|−2.67 [−3.767, −1.573]|
|Backward|9.32 (2.56)|10.18 (2.00)|1.87|.177|.04|−.86 [−2.119, .402]|

Group ηp² in prose p. 2 is .32. Forward span prose p. 3 gives the reverse direction, +2.67 [1.57, 3.77]. Fig. 1a p. 3 shows higher NH forward scores, ***p < .001.

## Amplitudes

Main Results pp. 3–4 and Table 2 p. 4. Header NH n = 28, CI n = 25, analysis-specific exclusions unclear. Table and text are separate evidence.

|Site and effect|Table F(df)|Table p|Table ηp²|Prose p. 4|
|---|---|---|---|---|
|FCz stimulus|77.498 (2,47)|<.001|.766|Wilks Λ .278, F(2,47) = 61.001, p < .001, overview ηp² .766|
|FCz group|1.356 (1,48)|.25|.028|No separate numeric line|
|FCz stimulus × group|13.554 (2,47)|<.001|.366|Wilks Λ .676, F(2,47) = 11.288, p < .001, overview ηp² .366|
|Pz stimulus|71.937 (2,49)|<.001|.746|Wilks Λ .161, F(1.65,49) = 71.937, p < .001, marked Greenhouse–Geisser|
|Pz group|.190 (1,50)|.665|.004|Matches table|
|Pz stimulus × group|1.736 (2,49)|.181|.066|Matches table|

Table 2 under each pairwise heading, followed by p. 4 text. Units µV. Reported contrasts align with NH minus CI.

|Site and stimulus|NH|CI|Table p|Text difference|Text SE|Text 95% interval|Text p|
|---|---|---|---|---|---|---|---|
|FCz novel|10.55 (4.40)|6.40 (4.93)|<.001|4.144|—|[1.405, 6.883]|.003|
|FCz target|2.80 (3.89)|3.56 (3.40)|.463|−.768|—|[−2.399, .863]|.463|
|FCz standard|2.02 (1.79)|2.61 (1.59)|.221|−.595|—|[−1.682, .492]|.221|
|Pz novel|8.468 (5.28)|8.861 (4.44)|.774|−.393|1.359|[−3.088, 2.302]|.774|
|Pz target|11.366 (5.28)|9.509 (4.46)|.163|1.857|1.311|[−.741, 4.456]|.163|
|Pz standard|2.134 (1.75)|2.594 (1.49)|.315|−.459|.453|[−1.362, .444]|.315|

Main p. 4 ends of FCz and Pz paragraphs, supplemented by Table 4 in the DOCX pp. 4–5. Means, SDs, t, df and p agree across both. The supplement adds sample sizes, differences, intervals and Levene tests. The main text gives d. Both supplement notes assume equal variances.

|Wave|NH n, M (SD)|CI n, M (SD)|NH − CI µV [95% interval]|t(df), p, d|Levene F, p|
|---|---|---|---|---|---|
|FCz novel − standard|27, 14.75 (5.56)|25, 7.34 (5.47)|7.41 [4.34, 10.49]|4.84 (50), <.001, 1.34|.02, .878|
|Pz target − standard|28, 10.32 (4.53)|25, 8.32 (3.05)|2.00 [−.20, 4.21]|1.83 (49), .074, .51|3.98, .052|

Figure checks in the PMC PDF. Blue represents CI and red NH. Fig. 2a p. 5 marks FCz novel ***p < .001. Fig. 2c is labelled Pz but closely resembles panel a, with target centers near 3–4 µV and the novel means far apart, unlike the Pz rows in Table 2. No exact values inferred from dots. Fig. 3a p. 6 shows the dashed FCz novel response higher in NH (***p < .001). Fig. 3b marks the Pz target response nonsignificant. Fig. 4a p. 7 shows difference waves with NH and CI FCz novel peaks described as about 12 and 5 µV, ***p < .001. Fig. 4b emphasizes the dashed Pz target contrast. Both figures mark 350–650 ms. Waveform peaks in grand averages and means of person-specific amplitudes are distinct quantities.

## Latencies

Main Table 3 p. 7, both site blocks despite the FCz-only caption. Every row pair says NH 28, CI 25. Ranks retain the table's labels. U and p also appear in the p. 5 text. The final column reproduces the effect-size label used in the table.

|Site and stimulus|NH rank|NH ms|CI rank|CI ms|U|p|ηp²|
|---|---|---|---|---|---|---|---|
|FCz novel|2.38|492.07 (48.19)|2.28|501.80 (67.27)|297.00|.345|.14|
|FCz target|2.23|486.79 (70.82)|2.00|502.72 (65.58)|305.50|.428|.13|
|FCz standard|1.39|415.81 (63.68)|1.72|464.32 (79.58)|224.50|.025*|.19|
|Pz novel|2.61|547.11 (88.8)|2.44|532.16 (83.97)|318.00|.569|.10|
|Pz target|2.32|517.59 (65.80)|2.40|554.72 (65.04)|250.00|.075|.11|
|Pz standard|1.07|404.50 (26.07)|1.16|422.72 (42.66)|245.50|.063|.15|

The p. 5 FCz paragraph agrees with the group means and SDs. The p. 5 Pz paragraph gives different NH and CI statistics in that order. Novel 501.80 (67.27) and 492.07 (48.19), target 502.72 (65.58) and 486.79 (70.82), standard 464.32 (79.58) and 415.81 (63.68). These repeat FCz with the groups exchanged. Its Pz effects are .10, .11, .15. Fig. 2b marks only FCz standard with *p < .05. Panel d has no star and its Pz centers visually favor Table 3. The rank magnitudes resemble rankings across three conditions. No actual Friedman χ² result is visible in these rows.

## Associations

Main pp. 1, 5 and Figs. 1b and 5b–c. Exact pairwise ns absent from p. 5. The text points to Fig. 3 for speech and Fig. 5 for span, but the graphs are on pp. 8 and 3, respectively.

|Variables and scope|Result p. 5|Panel, annotation and caption|
|---|---|---|
|Speech in noise × FCz novel amplitude, pooled|r = .368, p = .025, interval [.091, .592] level unspecified|Fig. 5b p. 8 prints r = .368 and p = .025. Caption labels it FDR.|
|Speech in noise × Pz target amplitude, pooled|rₛ = .400, p = .0125, interval [.134, .612] level unspecified|Fig. 5c p. 8 prints r = .4 and p = .0125. Caption labels it FDR.|
|Forward span × Pz target amplitude, CI per prose|r = .553, p = .004, FDR p = .001|Fig. 1b p. 3 prints r = .553 and p = .016. Caption labels .016 FDR. Blue symbols appear more numerous than the CI cohort, and the plotted range extends past that of the CI violin in panel a. The caption does not establish the scatter sample.|
|Forward span × speech in noise, follows sentence on CI|rₛ = .512, p = .009, 95% interval [.147, .757]|Scope not expressly repeated.|
|RT × Pz target latency, pooled|r = .06, p = .671|No panel identified.|
|RT × Pz target latency, CI|r = .043, p = .839|No panel identified.|

## Early components and interpretation

Main p. 4 and supplement pp. 3–4. Fig. 2s shows standard FCz responses and the supplement flags difficulty identifying N1, especially in NH. The main text describes no detected early difference. Supplement Table 2s concerns N1–P2, making the p. 4 reference to supplementary Table 2 in the Pz discussion unclear.

- FCz standard P2 − N1, NH 1.96 (.92), CI 2.54 (1.34) µV. Table 2s gives Levene F = 4.183, p = .046. Common variance t(51) = −1.843, p = .071, difference −.578, SE .314. Unequal variance t(41.94) = −1.805, p = .078, difference −.578, SE .320. The note gives d = .51 and interval [−1.22, .07] without assigning the interval to a row.
- Table 3s, N1 latency t(51) = −1.033, p = .307, difference −6.00 ms, SE 5.82, [−17.68, 5.67], d = .29. P2 latency t(51) = −.304, p = .762, difference −1.79 ms, SE 5.88, [−13.60, 10.02], d = .08. Group-specific latency means are absent. Displayed p-value and df line breaks checked against DOCX cells.
- Main abstract p. 1 and discussion pp. 6–9. Authors interpret lower novel response as impaired automatic attention, target findings as preserved controlled attention and potential compensation, and poorer speech and forward span as functional difficulties. They describe P3 as predictive and suggest training, device and assessment applications. The design tests contemporaneous associations. The authors acknowledge lack of direct network evidence, limited sample and age range, a single SNR, device variation, spatial limitations, unequal sensation levels and cross-sectional assessment. Equivalence, causality, clinical efficacy and individual prediction are not established by the results extracted here.
