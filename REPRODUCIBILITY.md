# Reproduce the audit

## Minimal replay

From the repository root, run `python3 -BS verify.py --core` with CPython 3.12 or later. This mode requires only the standard library. It checks the inventory, frozen reading hashes, internal link targets and claim structure. It regenerates the rational interval, lattice and grid results, the [compact contrast checks](results/compact.csv), all [conditional rank bounds](results/friedman.csv) and the [rank example log](verification/rankmoments.txt). It independently checks the exact rank fractions, tests the registry ledger and reads the distributed workbook directly as XML. The workbook check compares source fields, references and saved formula results. Recalculation uses a separate option. It skips package pins, R, figures, the rest of the numerical analysis, source comparisons and Lean. We tested 3.12 and 3.14 with site packages disabled.

## Complete numerical replay

Start in the repository root on Linux. The [environment](verification/environment.txt) used CPython 3.14.4, base R 4.5.2, Poppler 26.01.0 for source figures, and Lean 4.36.0. Put Rscript on PATH. No CRAN packages are used. A virtual environment outside the checkout keeps the file inventory exact.

```bash
sha256sum --quiet -c SHA256SUMS
W=$(mktemp -d)
python3.14 -m venv "$W/env"
source "$W/env/bin/activate"
python -m pip install -r requirements.txt
python -B verify.py
```

The numerical verifier checks the manifest, file inventory, reading hashes, Python pins, claim IDs, evidence paths, allowed verdicts and local links. It invokes each Python stage with the running interpreter. It regenerates **25 CSVs, two figures and four logs** in a temporary directory and requires byte identity. It also rebuilds [33 figure files](PLATES.md) from the regenerated results, aggregate tables and stored waveform log. All must match byte for byte. A [separate matrix calculation](analysis/verify_surface.R) in base R verifies the gap, standard error, degrees of freedom and two-sided probability at every point on the 81 × 81 covariance grid with relative tolerance 10⁻¹⁰. Every classification at .05 must agree. These scenarios carry no probability weights. It runs [selected quantitative checks](analysis/decisions.py) against the regenerated data and the stored waveform log. External verification regenerates that log from the original graphics. The checks cover explicit conditions, not every prose statement or the validity of the scientific interpretation.

Ten disposable input mutations change group, site, header unit, denominator df, adjusted p labels, digit mean, RT unit, correlation precision, sex count and speech U. Four further mutations replace a ledger verdict with “reproduced”. Each must fail and the restored controls must pass. All numerical replays are offline after setup. Developers can regenerate in place with `bash analysis/run.sh`. The separate maintainer option `--manifest` writes the inventory and runs no tests. A manifest cannot authenticate itself. Check the commit separately.

## Recalculate the spreadsheet

Run `python -B verify.py --office` with LibreOffice's `soffice` on PATH to add workbook recalculation. Combine the flags as `python -B verify.py --full --office --sources "$W"` to include every check. The [spreadsheet verifier](analysis/check_workbook.py) can also run alone with `python3 -BS analysis/check_workbook.py --office`. Keep a writable temporary folder and home directory.

The verifier checks 324 source fields, including deliberately empty cells, and ties 153 Excel results to the Python and R CSVs. The optional run removes all cached formula results from seven temporary copies. It uses a separate profile per copy and compares every recalculated control formula with the workbook, allowing 10⁻⁶ absolute error for numeric results. Six modified copies test latency transposition, the digit-span interaction, a blank amplitude, a zero amplitude, the two covariance assumptions and the equivalence margin. The original remains unchanged. See the [log](verification/workbook.txt) and [authoring notes](workbook/WORKBOOK.md).

The authoring engine and LibreOffice initially disagreed on an exact comparison of a sum of proportions with one. The final formula rounds that sum to ten decimal places before checking the 100% label. The unrounded sum remains visible. This is a display consistency check. The optional test used LibreOfficeDev, with no Microsoft Excel desktop session. The JavaScript authoring package was supplied privately in the build environment. No authoring package is needed to read the workbook, inspect its formulas or run the verifier.

## Full proofs and optional external source verification

Install elan and provision the toolchain from [lean-toolchain](formal/lean-toolchain). Dependency retrieval needs network access or a compatible cache. The pinned [Lake manifest](formal/lake-manifest.json) includes the exact mathlib and transitive revisions.

```bash
(cd formal && lake exe cache get)
python -B verify.py --full
```

To include the primary source checks, put the three exact [PMC files](DATA.md) outside the repository. The following commands use their versioned archive addresses. Keep the supplement private to the verification process.

```bash
base=https://pmc-oa-opendata.s3.amazonaws.com/PMC12569192.1
curl -fsSL "$base/PMC12569192.1.pdf" -o "$W/aws.pdf"
curl -fsSL "$base/PMC12569192.1.xml" -o "$W/aws.xml"
curl -fsSL "$base/41598_2025_24476_MOESM1_ESM.docx" -o "$W/supplement.docx"
python -B verify.py --full --sources "$W"
```

The external checks verify the pinned file bytes, reconcile JATS and Word tables, extract aggregate S1 diagnostics and replay graphical measurements. Poppler's pdfimages must be on PATH. Temporary panel JPEGs are deleted. No source file is tracked. Compare [source](verification/sources.txt), [panel](verification/figures.txt), [visible mark](verification/visible.txt) [waveform](verification/waveforms.txt) and [article-to-registry](verification/registry.txt) logs. The last check verifies ten article fields against the pinned XML. The 18 registry fields were transcribed manually from the indexed record. Live retrieval of the registry returned HTTP 503. See [source limitations](REGISTRATION.md). Three additional in-memory source challenges alter precision, a unit and an NH count. They test rejection and restoration against the source-derived fields. A changed archive hash requires a new version review.

## Release environment and limitations

We used separate local clones, a fresh environment installed from a prefilled wheel directory using the [pins](requirements.txt), a freshly unpacked Ubuntu R package, an empty home per clone and a minimal environment. The optional [R wrapper](verification/prepare-r.sh) takes a local r-base-core_4.5.2-1ubuntu2_amd64.deb and an absent destination directory, verifies the package SHA-256 and supports one script argument. Place its bin directory on PATH. Shared components include the interpreter, OS, fonts, Poppler, Lean toolchain and cached dependencies. Project modules build from source. We used a writable copy of the local mathlib cache with package links under ignored .lake directories. An online cold download, different hardware, GitHub Actions and a new operating system were not tested. Library, rendering or platform changes can affect strict byte comparison.

During development a read-only cache prevented Lake from recording dependency hashes. A writable copy resolved this. Draft proofs required a noncomputable moment definition, an explicit infimum argument and correction of a false draft inequality. The prose FCz interaction pair is compatible under nearest rounding. The final theorem tests the distinct table F against the prose lambda. An initial untargeted rank search exhausted its draw limit. The final generator shifts one synthetic group to search efficiently for examples. Link checks caught unfinished document references during assembly. The intended false Lean theorem is rejected in the full test. See [proof scope](PROOF_STATUS.md).

The initial verifier's use of a bare Python command could select the wrong interpreter when launched by an absolute path. Its source parser could accept a loss of printed precision. Both failures were reproduced and fixed. We tested a direct interpreter launch without activating the environment and challenged .400 → .4, which changes the implied precision.

The [first R script](analysis/check.R) transcribes the sources directly. Python reads separate CSVs. The first 233 comparisons include intermediate quantities and inputs, with relative or absolute tolerance 10⁻⁷. The [additional R checks](analysis/extend.R) compare 122 quantities for within-site bounds (32), the original diagonal scenarios (48), two wave allocations (6) and four-peak scenarios (36). The extended comparison uses relative tolerance 10⁻⁷ and absolute tolerance 10⁻¹². Most of the extra checks were implemented independently by a methods reviewer. The lead added the four-peak analysis to both languages using scalar expansion in Python and matrix projection in R. The two groups of comparisons reached maximum absolute discrepancies of 2.13 × 10⁻¹⁴ and 4.96 × 10⁻¹¹. The counts describe numerical cross-checks, including repeated values. Three additional R model fits check constructed covariance examples against specified targets. The two programs share statistical premises. R does not independently reproduce the entire Python analysis, visual extraction or formal proofs. Nothing here reruns SPSS, reconstructs original children or processes raw EEG.

## Recorded clean runs

The [1.2 numerical transcript](verification/extension-clean.txt) covers [644b24d](https://github.com/mi-rae-lab/badarni-zahalka-2025-audit/commit/644b24de228369b48dfb692d0a30dd746d8fcb17) and includes `--full --office --sources`. The transcript records standard output. A font cache warning from a concurrent LibreOffice startup on standard error contained local paths and was omitted. Creating an empty writable font cache directory in the new home avoids this race. The verification and Git checks passed. This run reuses the pinned tools from the second review in a new clone with independent Git objects, an empty project build directory and a fresh home.

The [second review transcript](verification/review-clean.txt) covers the numerical revision at [2dc9ec6](https://github.com/mi-rae-lab/badarni-zahalka-2025-audit/commit/2dc9ec66e4787e7ad709e576718f753976c2aae1). The next revision clarifies the multiplicity example, strengthens the corresponding decision checks, aligns the Lean package version and records that run. The [original transcript](verification/clean.txt) covers the 1.0 series. Each transcript ends with the verified Git revision. It comes from a new clone with independent Git objects, no previous project build and separate Python and R installations as described above. The command was `python -B verify.py --full --sources "$W"`, followed by `git fsck --full`, a clean-tree check and `git rev-parse HEAD`. The transcript precedes its own inclusion. The final archive checksums identify the distribution revision separately.
