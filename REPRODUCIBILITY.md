# Reproduce the audit

Start in the repository root on Linux. The [environment](verification/environment.txt) used CPython 3.14.4, base R 4.5.2, Poppler 26.01.0 for source figures, and Lean 4.36.0. Put Rscript on PATH. No CRAN packages are used. A virtual environment outside the checkout keeps the file inventory exact.

```bash
sha256sum --quiet -c SHA256SUMS
W=$(mktemp -d)
python3.14 -m venv "$W/env"
source "$W/env/bin/activate"
python -m pip install -r requirements.txt
python -B verify.py
```

The quick verifier checks the manifest, file inventory, reading hashes, Python pins, claim references and local links. It regenerates results in a temporary directory from the input CSVs and analysis code. It requires byte identity for derived CSVs, both figures and two model logs. Six disposable mutations change a group, site, unit, denominator df, adjusted p labels and a digit mean. Each must fail and restored data must pass. The core replay requires no access to study records or network after setup. To regenerate in place in a development copy run `bash analysis/run.sh`. A manifest cannot authenticate itself. Check the commit identity separately.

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

The external checks verify the pinned file bytes, reconcile JATS and Word tables, extract aggregate S1 diagnostics and replay graphical measurements. Poppler's pdfimages must be on PATH. Temporary panel JPEGs are deleted. No source file is tracked. Compare [source](verification/sources.txt), [panel](verification/figures.txt) and [visible mark](verification/visible.txt) logs. A changed archive hash requires a new version review.

## Release environment and limitations

We used separate local clones, a fresh environment installed from a prefilled wheel directory using the [pins](requirements.txt), a freshly unpacked Ubuntu R package, an empty home per clone and a minimal environment. The optional [R wrapper](verification/prepare-r.sh) takes a local r-base-core_4.5.2-1ubuntu2_amd64.deb and an absent destination directory, verifies the package SHA-256 and supports one script argument. Place its bin directory on PATH. Shared components include the interpreter, OS, fonts, Poppler, Lean toolchain and cached dependencies. Project modules build from source. We used a writable copy of the local mathlib cache with package links under ignored .lake directories. An online cold download, different hardware, GitHub Actions and a new operating system were not tested. Library, rendering or platform changes can affect strict byte comparison.

During development a read-only cache prevented Lake from recording dependency hashes. A writable copy resolved this. Draft proofs required a noncomputable moment definition, an explicit infimum argument and correction of a false draft inequality. The prose FCz interaction pair is compatible under nearest rounding. The final theorem tests the distinct table F against the prose lambda. An initial untargeted rank search exhausted its draw limit. The final generator shifts one synthetic group to search efficiently for examples. Link checks caught unfinished document references during assembly. The intended false Lean theorem is rejected in the full test. See [proof scope](PROOF_STATUS.md).

The independent R script transcribes the sources directly. Python reads separate CSVs. The 233 comparisons include intermediate quantities and inputs, with relative or absolute tolerance 10⁻⁷. The two programs share statistical premises. R does not independently reproduce the entire Python analysis, visual extraction or formal proofs. Nothing here reruns SPSS, reconstructs original children or processes raw EEG.

## Recorded clean run

The [clean transcript](verification/clean.txt) ends with the verified Git revision. It comes from a new clone with independent Git objects, no previous project build and separate Python and R installations as described above. The command was `python -B verify.py --full --sources "$W"`, followed by `git fsck --full`, a clean-tree check and `git rev-parse HEAD`. The transcript precedes its own inclusion. The final archive checksums identify the distribution revision separately.
