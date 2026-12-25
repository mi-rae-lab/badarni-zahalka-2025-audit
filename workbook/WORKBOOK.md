# Independent Excel verification

[Open the workbook](Independent_Verification.xlsx) in a recent Excel or LibreOffice Calc and enable automatic recalculation. All 15 sheets work offline. Only the three publication links in `Inputs!B85:B87` require internet access. The workbook contains no macros, external workbook references or participant data.

## Trace an estimate

Start with `Summary!D10:D12`. The Pz target latency difference is +37.13 ms for Table 3 and −15.93 ms for the prose. Both differences use the cochlear implant group minus the normal hearing group. Follow the formulas to `Latency!C12`, `Latency!C15` and `Latency!J27`. Rows 21–26 compare each Pz mean and SD in the prose with the opposite group's FCz value. All 12 match at the displayed precision. This correspondence leaves the correct values, the actual rank inputs and the reason for the pattern unresolved.

Use a copy. Blue numbers on pale yellow are source values or assumptions. Change one at a time, preserve row order and units, then restore the original value. Some missing or incompatible inputs return `n.a.`. The guards check selected model conditions only. They cannot validate a new study design. The small markers in column A support keyboard navigation between sections.

| Sheet | What to inspect |
| --- | --- |
| Summary | Claim IDs link the interpretation to [claims.csv](../claims.csv). Column D references the corresponding analysis. |
| Guide | Rows 8–15 set the tail level, measurement allowance, display unit, two correlations, BH family, filler probability and equivalence margin. |
| Inputs | Aggregate data, printed labels, count assumptions, page and table locators. The table and prose latency columns remain separate. |
| Demographics | Pearson χ² for 2 × 2 counts without continuity correction, pooled group comparisons and recombined age moments. |
| Amplitude | Welch intervals, separate-peak contrasts under eight assumed allocations, and the prose versus Table 2 p labels. |
| Latency | Table and prose estimates, the reversed-group comparison and a normal approximation for target U without ties. |
| DigitSpan | Complete paired, pooled two-task model. The interaction constrains covariance. The group F is then implied by the variance of the sum. |
| EEG | Channel limits, percentages, an integer count check and a conditional bound on rereferenced rank. |
| Correlation | Two-sided t references. Spearman values are approximate and pair counts are assumptions. |
| FDR | Unweighted Benjamini–Hochberg examples. Each family assigns one shared probability to unreported tests. Cutoffs and adjusted p values have separate columns. |
| Equivalence | Two one-sided tests for three allocations. The default ±2 µV margin is illustrative. The article supplies no clinical justification for it. |
| Covariance | Raw peak comparisons using separate chosen within-child correlations or a grid of common correlations. |
| Waves | Printed counts and one lower-overlap alternative for the difference waves. The post hoc two-test correction illustrates sensitivity to family choice. |
| Precision | Conservative group F ranges under nearest rounding and positive truncation. See [exact enclosures](../results/enclosures.csv) for rational checks. |
| Checks | Baseline reconciliation of 153 numerical quantities against the Python and R implementations. |

Try changing `Inputs!I16` to 500. The match count falls to 11. Changing `Guide!C15` to 4.2 puts the nominal interval inside the proposed margin. Neither edit establishes a correction or a defensible margin.

## Numerical scope

The formulas share the repository's transcription in [data](../data/) and independently recompute the selected results. They cannot verify participant-level processing, actual inclusion, multiplicity choices or the original software configuration. Scenario bounds require the assumptions in [SECOND_REVIEW.md](../SECOND_REVIEW.md) and [ALL_OBSERVED.md](../ALL_OBSERVED.md). A p ceiling above a threshold leaves the question open. The spreadsheet uses the numerical minimum-df bounds. The separate rational bounds can be wider.

For a two-sided Student tail at t with ν degrees of freedom, the workbook evaluates the regularized incomplete beta function at ν/(ν + t²) with shapes ν/2 and 1/2. Inverting that function gives the critical value. This retains fractional Welch degrees of freedom. Equivalence intervals use coverage 1 − 2α, whereas the primary Welch intervals use 1 − α.

In `Checks!B8:H160`, column C references a live formula identified in H. D and E are the two fixed reference values. F calculates the larger absolute deviation. G flags any missing value or deviation above `C163` (0.000001 in each row's units). `E163` counts flags. A changed input may legitimately produce a flag. This absolute tolerance accommodates spreadsheet distribution algorithms and CSV precision. It does not certify relative accuracy in very small tails.

The reference keys use [python.csv](../results/python.csv) and [r.csv](../results/r.csv). For the additional checks in [independent.csv](../results/independent.csv), the Python counterparts come from [within_site.csv](../results/within_site.csv) for the FCz and Pz count scenarios, [contrast.csv](../results/contrast.csv) for the amplitude correlation grid and [all_observed.csv](../results/all_observed.csv) for the two wave scenarios. These references do not feed the primary calculations.

## Rebuild and verify

The supplied file can be recalculated without the authoring environment. Rebuilding the layout requires Node.js with the OpenAI `@oai/artifact-tool` package available to the script. The build used Node.js 24.24.0 and the bundled spreadsheet runtime. From the repository root, use a separate output directory.

```sh
node workbook/build.mjs ../workbook-replay
```

Set `AUDIT_PREVIEWS` to a directory for optional PNG previews. The builder reopens the exported file, tests baseline agreement and performs 12 in-memory tests of changed inputs or settings, restoring each value before the next test. Compare numerical values and formulas across builds. ZIP metadata may differ.

All 1,320 formula cells had cached values with no spreadsheet errors. At baseline all 153 comparisons passed. The maximum absolute discrepancy was below 9.91 × 10⁻⁷ in the supplied caches and below 4.70 × 10⁻¹¹ after forcing recalculation in LibreOfficeDev 26.8.0.0.alpha0. Desktop Microsoft Excel was not available for testing.
