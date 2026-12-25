# Release 1.1.0 · Audit of Badarni-Zahalka et al. (2025)

This release examines the claim of selectively impaired automatic attention in early bilateral cochlear implant users. Evidence for smaller FCz novelty responses survives scrutiny. Target equivalence remains unestablished, and conflicting Pz summaries prevent a firm conclusion about latency. The audit separates published results from sensitivity analyses and exposes the assumptions behind both supportive and critical findings.

The release includes a [claim ledger](claims.csv), [two frozen readings](readings/frozen.sha256), [two new figures](figures), [independent numerical implementations](analysis), [formal proofs](formal) and [replay instructions](REPRODUCIBILITY.md). Check the [file manifest](SHA256SUMS) before running code. The plain source ZIP contains a snapshot. The Git bundle preserves the protocol and later revisions. Distribution hashes are recorded outside the tree to avoid self-reference. No digital signature is implied.

## Changes from 1.0.0

The [second review](SECOND_REVIEW.md) adds a direct analysis of novelty relative to standard, separates five comparisons, retires the unequal-count approximation, and tests the within-child rank information. It finds a possible graphical inconsistency in [supplementary Figure 2s](WAVEFORMS.md). The printed difference-wave counts permit a marginal [conditional bound](ALL_OBSERVED.md) that does not carry over to all test-compatible scenarios. The main conclusion about preservation is unchanged.

The ledger now distinguishes model compatibility from arithmetic reproduction. New checks cover source precision, unit labels, selected verdicts, 122 further Python/R quantities and six additional Lean statements. A standard-library subset can be run with Python 3.12 or later. The previous public snapshot remains available at [4408a17](https://github.com/mi-rae-lab/badarni-zahalka-2025-audit/tree/4408a17bcadab44e9a497bb9f50579bb37602c99).

## Contributions and limits

The requester selected the paper, questions, preliminary leads, publication account and public scope. Codex, identified in this session as based on GPT-6, performed source retrieval, analysis, code and proof writing, testing, graphics and English drafting. Separate fresh-context AI readers made the initial extractions. Reader A later implemented the independent R replay and XML/DOCX checks. Reader B later measured the figures. Separate AI review explored alternative models. A further code review checked assumptions, arithmetic and negative tests. For this revision, three fresh-context AI reviewers contributed a methods critique, independent computations, figure checks, source verification and code tests. The lead reviewed and integrated their work. These roles shared a system and are susceptible to common errors. No human peer review, author confirmation, institutional affiliation or clinical endorsement is represented.

The article remains the cited authors' work. The publishing account identifies the repository in citation metadata. Git identities identify automated work. No personal authorship is inferred. No new software or content license is asserted. No study participant records, source PDFs or original article illustrations are distributed. No contact was made with the authors or journal.

## Change history

- The first commit fixed the post-publication protocol and disclosed advance knowledge.
- The second preserved the independent extractions and their hashes.
- The computational revision added reconciled aggregates, executable countermodels, proof files, graphical checks and numerical results.
- The documentation and verification revisions added the claim index, interval sensitivity for the reported speech associations, negative controls and clean-run evidence. The protocol records exploratory additions.

For changes, preserve both original readings, identify the affected claim ID, give the source location and add a new revision with updated evidence. The checks authenticate file consistency relative to the selected snapshot. They cannot establish the original study's unreported inputs.
