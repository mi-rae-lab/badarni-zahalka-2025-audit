# Evidence record and adjudication

All sources were checked on **25 December 2026**. The work is the 28 October 2025 version of Badarni-Zahalka et al., Scientific Reports 15, 37563. Article pagination below is 1–15. Supplement table and figure IDs take priority over pagination because the DOCX reflows.

|Source|Access and use|SHA-256 when obtained|
|---|---|---|
|[Publisher HTML](https://www.nature.com/articles/s41598-025-24476-9) and [PDF](https://www.nature.com/articles/s41598-025-24476-9.pdf)|Browser-indexed publisher versions examined. Both show the same interpolation wording. Direct file requests returned 503. No byte-equivalence claim.|Unavailable for these hosts|
|[PMC HTML](https://pmc.ncbi.nlm.nih.gov/articles/PMC12569192/)|Direct HTML saved for comparison. Some browser views hit access checks.|0742fda2f2678e1f63906189aee8aa6926bf6cb5214971121968084eae84ead3|
|[PMC version 1 PDF](https://pmc-oa-opendata.s3.amazonaws.com/PMC12569192.1/PMC12569192.1.pdf)|Publisher typesetting, tables and visual review. Replay name aws.pdf.|8d3166f56aa48e0418baf1f8b54a0df89abf70b6a92ce9937d044ce5c34b1a7a|
|[PMC version 1 XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC12569192.1/PMC12569192.1.xml)|Machine comparison of narrative, captions and tables. Replay name aws.xml.|b8063eb1a85768122e003912a99dcbe9c7fc9146d66ee8e3c948c5a369108048|
|[Supplementary material 1](https://pmc-oa-opendata.s3.amazonaws.com/PMC12569192.1/41598_2025_24476_MOESM1_ESM.docx)|S1s–3s, Table 4 and Figs 1S–2s. Replay name supplement.docx. Includes sensitive clinical rows. Only aggregates retained.|06a39dbfeadc29183512fe52ba591a83bb21c06072a4ed45b3b34b2f022fc51a|
|[PubMed](https://pubmed.ncbi.nlm.nih.gov/41152397/) via [Europe PMC MED](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:41152397&format=json&resultType=core)|PubMed browser challenge. MED record confirms DOI, PMID, PMC ID and supplement.|996c1c7a4149f4f16dd79294c1ad21947926fab2ef962e9f45d083bcf5c932d9|
|[Crossref](https://api.crossref.org/works/10.1038/s41598-025-24476-9)|Article relation and update fields, indexed 17 August 2026.|a993ec001d4bb531cc8856dbeef996a88679421834a791fbc7e97359c0e9c343|
|[OpenAlex](https://api.openalex.org/works/https://doi.org/10.1038/s41598-025-24476-9)|Work W4415617334, updated 11 December 2026, no retraction flag.|8b986d23547f37c42f525c34f893a33514d702e6786047f17bf7166bd5e4e13d|
|[DataCite](https://api.datacite.org/dois?query=relatedIdentifiers.relatedIdentifier:10.1038%2Fs41598-025-24476-9)|No linked item in this query.|5c4277d8ab712cedc767c35bfc99551798930d6f93049c4dd8f4757b0faa2990|
|[BEARS preprint PDF](https://www.medrxiv.org/content/medrxiv/early/2026/08/06/2026.08.04.26359667.full.pdf)|Citation context verified on lines 116–121 and 530–532.|606a98e8c1007d600b6d9b5296615804982ae49757d962178b93b7ec2f2b3542|

Dynamic records may change. [Citation lookup details](IMPACT_ASSESSMENT.md) include one citing preprint. No correction, retraction, updated analysis or substantive formal comment was located in the checked versions, relations or web searches. Page 12's data statement refers to the article and author inquiries. Searches by article title, DOI and author, including GitHub, OSF, Zenodo and Figshare, did not locate open EEG, trial files, paired outcomes, syntax or an analysis repository. The supplement includes individual clinical descriptors but no complete endpoint matrix. We did not contact the authors or journal. Search coverage cannot establish absence.

## Independence and reconciliation

The [initial plan](PROTOCOL.md) was the sole file in the first local commit. The lead knew five suggested discrepancies. Readers [A](readings/a.md) and [B](readings/b.md) were separately initialized without the prior conversation and given the same neutral request for design, locations, groups, summaries, tests, uncertainty, methods, interpretation and precise source locations, with article links. Follow-up logistics specified English files and exclusion of participant data. Neither was supplied the leads, earlier code or a candidate report. The two [original hashes](readings/frozen.sha256) were committed before adjudication. Their independent extraction is contextual separation within one AI system. Both saw the same published evidence. There is no blinded human replication.

|Evidence|Reader comparison and source decision|
|---|---|
|Cohort and Table 1|Both recorded the same group summaries, counts and duplicate F. Both numerical versions of η² were retained. Use prose for two malformed table p cells and preserve the anomaly in the log. B additionally summarized the clinical table. A later independent OOXML pass confirmed the aggregates.|
|Table 2 and page 4|Agreement on group order, six pairs, differing F rows and FCz novelty probabilities. Preserve table and narrative separately. Do not infer a joint-model statistic.|
|Table 3 and page 5|Both recorded the full reversal of FCz descriptive pairs in Pz prose. Keep both branches. Figure 2d favors the table as a display.|
|Figs 1–5|Both flagged panel 2c and the span scatterplot. B counted isolated marks. Follow-up calibrated readings use aggregate geometry only. Grand averages and mean individual peaks remain separate.|
|Supplement and associations|Both identified differing difference-wave n, Pz df tension, 75/15/15 and conflicting adjusted labels. Supplementary early analysis concerns N1–P2. Cross-references on p. 5 point to Figs 3 and 5 where Figs 5 and 1 contain the corresponding plots. No label was silently reassigned.|

The lead compared both readings to the primary layout and tables. [Field checks](verification/sources.txt) cover 349 populated and 31 blank fields in 48 rows, excluding internal labels and declared scenarios. A pass means the transcription matches a source, even where sources disagree.

## Data dictionary

- [ERP](data/erp.csv) uses F/P for FCz/Pz and N/T/S for novel/target/standard. Each row is a group cell. Amplitudes in µV are from Table 2, latencies in ms and ranks from Table 3, prose columns from p. 5. n is nominal for amplitude.
- [Site comparisons](data/sites.csv) preserve NH minus CI, p labels, U and η². [F tests](data/tests.csv) preserve the stated df and distinguish text from tables. [Other groups](data/groups.csv) are CI first. [Correlations](data/correlations.csv) distinguish reported labels and assumed n.
- [Claim index](claims.csv) separates reproduced aspects, internal conflicts, conditional mismatches, unresolved questions and raw-data requirements. A reproduced entry can mean demonstrated compatibility, with remaining limitations in its own row. [Outputs](results) are derived. [Visible marks](VISIBLE.md) are graphical evidence only. Integer bins, rank examples, changed counts and covariance witnesses are synthetic.
- Source article and supplementary materials retain their own terms, including the article's CC BY-NC-ND 4.0 notice. This repository distributes no article PDF, original graphic, participant listing, individual mark coordinates or archive copy. No license for third-party material is granted.
