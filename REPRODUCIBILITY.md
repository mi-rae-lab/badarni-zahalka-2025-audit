# Reproduce the audit

## Minimal replay

From the repository root, run `python3 -BS verify.py --core` with CPython 3.12 or later. This mode requires only the standard library. It checks the inventory, frozen reading hashes, internal link targets and claim structure. It regenerates the rational interval, lattice and grid results, the [compact contrast checks](results/compact.csv), all [conditional rank bounds](results/friedman.csv) and the [rank example log](verification/rankmoments.txt). It independently checks the exact rank fractions. It skips package pins, R, figures, the rest of the numerical analysis, source comparisons and Lean. We tested 3.12 and 3.14 with site packages disabled.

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

The numerical verifier checks the manifest, file inventory, reading hashes, Python pins, claim IDs, evidence paths, allowed verdicts and local links. It invokes each Python stage with the running interpreter. It regenerates **25 CSVs, two figures and four logs** in a temporary directory and requires byte identity. It runs [selected quantitative checks](analysis/decisions.py) against the regenerated data and the stored waveform log. External verification regenerates that log from the original graphics. The checks cover explicit conditions, not every prose statement or the validity of the scientific interpretation.

Ten disposable input mutations change group, site, header unit, denominator df, adjusted p labels, digit mean, RT unit, correlation precision, sex count and speech U. Four further mutations replace a ledger verdict with “reproduced”. Each must fail and the restored controls must pass. All numerical replays are offline after setup. Developers can regenerate in place with `bash analysis/run.sh`. The separate maintainer option `--manifest` writes the inventory and runs no tests. A manifest cannot authenticate itself. Check the commit separately.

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

The external checks verify the pinned file bytes, reconcile JATS and Word tables, extract aggregate S1 diagnostics and replay graphical measurements. Poppler's pdfimages must be on PATH. Temporary panel JPEGs are deleted. No source file is tracked. Compare [source](verification/sources.txt), [panel](verification/figures.txt), [visible mark](verification/visible.txt) and [waveform](verification/waveforms.txt) logs. Three additional in-memory source challenges alter precision, a unit and an NH count. They test rejection and restoration against the source-derived fields. A changed archive hash requires a new version review.

## Release environment and limitations

We used separate local clones, a fresh environment installed from a prefilled wheel directory using the [pins](requirements.txt), a freshly unpacked Ubuntu R package, an empty home per clone and a minimal environment. The optional [R wrapper](verification/prepare-r.sh) takes a local r-base-core_4.5.2-1ubuntu2_amd64.deb and an absent destination directory, verifies the package SHA-256 and supports one script argument. Place its bin directory on PATH. Shared components include the interpreter, OS, fonts, Poppler, Lean toolchain and cached dependencies. Project modules build from source. We used a writable copy of the local mathlib cache with package links under ignored .lake directories. An online cold download, different hardware, GitHub Actions and a new operating system were not tested. Library, rendering or platform changes can affect strict byte comparison.

During development a read-only cache prevented Lake from recording dependency hashes. A writable copy resolved this. Draft proofs required a noncomputable moment definition, an explicit infimum argument and correction of a false draft inequality. The prose FCz interaction pair is compatible under nearest rounding. The final theorem tests the distinct table F against the prose lambda. An initial untargeted rank search exhausted its draw limit. The final generator shifts one synthetic group to search efficiently for examples. Link checks caught unfinished document references during assembly. The intended false Lean theorem is rejected in the full test. See [proof scope](PROOF_STATUS.md).

The initial verifier's use of a bare Python command could select the wrong interpreter when launched by an absolute path. Its source parser could accept a loss of printed precision. Both failures were reproduced and fixed. We tested a direct interpreter launch without activating the environment and challenged .400 → .4, which changes the implied precision.

The [first R script](analysis/check.R) transcribes the sources directly. Python reads separate CSVs. The first 233 comparisons include intermediate quantities and inputs, with relative or absolute tolerance 10⁻⁷. The [additional R checks](analysis/extend.R) compare 122 quantities for within-site bounds (32), the original diagonal scenarios (48), two wave allocations (6) and four-peak scenarios (36). The extended comparison uses relative tolerance 10⁻⁷ and absolute tolerance 10⁻¹². Most of the extra checks were implemented independently by a methods reviewer. The lead added the four-peak analysis to both languages using scalar expansion in Python and matrix projection in R. The two groups of comparisons reached maximum absolute discrepancies of 2.13 × 10⁻¹⁴ and 4.96 × 10⁻¹¹. The counts describe numerical cross-checks, including repeated values. Three additional R model fits check constructed covariance examples against specified targets. The two programs share statistical premises. R does not independently reproduce the entire Python analysis, visual extraction or formal proofs. Nothing here reruns SPSS, reconstructs original children or processes raw EEG.

## Recorded clean run

The [second review transcript](verification/review-clean.txt) covers the numerical revision at [2dc9ec6](https://github.com/mi-rae-lab/badarni-zahalka-2025-audit/commit/2dc9ec66e4787e7ad709e576718f753976c2aae1). The next revision clarifies the multiplicity example, strengthens the corresponding decision checks, aligns the Lean package version and records that run. The [original transcript](verification/clean.txt) covers the 1.0 series. Each transcript ends with the verified Git revision. It comes from a new clone with independent Git objects, no previous project build and separate Python and R installations as described above. The command was `python -B verify.py --full --sources "$W"`, followed by `git fsck --full`, a clean-tree check and `git rev-parse HEAD`. The transcript precedes its own inclusion. The final archive checksums identify the distribution revision separately.
