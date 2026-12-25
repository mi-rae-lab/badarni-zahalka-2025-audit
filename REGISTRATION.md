# What does the study registration establish?

**The record describes the major outcomes, but its public date is too late to establish prospective specification.** [ISRCTN14072313](https://www.isrctn.com/ISRCTN14072313) was registered 464 days after recorded study completion and 15 days after journal receipt of the [ERP article](https://doi.org/10.1038/s41598-025-24476-9). A plan may have existed earlier. These dates do not tell us when investigators chose outcomes, inspected waveforms or fixed statistical contrasts.

## Linkage and timeline

The registry identifies an observational study of attention using an auditory oddball task in Jerusalem. The investigator, institution, implant history, group sizes, tasks, outcome descriptions and components of the ethics reference agree closely with the article. We treat this as a likely study match. The article XML contains no ISRCTN identifier, and we found no explicit link to the article in the registration. The same approval number also appears in a [separate visual evoked-potential report](https://pmc.ncbi.nlm.nih.gov/articles/PMC11940883/). That number alone cannot identify a dataset. Individual overlap across studies was neither checked nor assumed.

Dates use day/month/year in the [registry PDF](https://www.isrctn.com/pdf/ISRCTN14072313). Article pages refer to the [typeset report](https://pmc-oa-opendata.s3.amazonaws.com/PMC12569192.1/PMC12569192.1.pdf). The [field ledger](data/registration.csv) provides source links and ISO dates.

|Date|Event|Location|
|---|---|---|
|May 2020|Start of the period described in the registry summary|Registry p. 2|
|8 February 2021|Ethics approval, HMO-0881-20|Article pp. 9 and 14, date on p. 14|
|6 July 2021|Ethics approval, 0881-20-HMO|Registry pp. 2–3|
|10 August 2022|First enrolment|Registry p. 5|
|9 January 2024|Last enrolment and completion|Registry pp. 3 and 5|
|2 April 2025|Manuscript received|Article p. 12|
|17 April 2025|Registry submission, registration and displayed last edit|Registry p. 1|
|14 and 28 October 2025|Acceptance and publication, respectively|Article p. 12 and publication metadata|

The two approval dates differ. Both precede the first recorded enrolment. The summary's start month may include preparation. Different approval stages, an amendment or transcription could explain the dates. Dated approval records would clarify this. There is no basis here for inferring recruitment before approval.

## Outcomes and interpretation

|Item|Registry pp. 2–3|Article|Assessment|
|---|---|---|---|
|Frontal Novelty P3|Primary amplitude and latency. Lower amplitude and longer latency predicted in the implant group.|The introduction asks about novelty relative to standard. The FCz novel response was smaller. The novel latency difference was +9.73 ms, U = 297, p = .345 (pp. 2, 4–5).|Amplitude supports the stated direction. The latency test gives no clear support for delay. A significant FCz **standard** latency result concerns another stimulus.|
|Parietal Target P3|Primary amplitude and latency. Both expected to be preserved.|The Pz target amplitude comparison reports p = .163. The latency test reports p = .075. The mean difference changes sign between p. 5 and Table 3.|The record clarifies why the latency discrepancy matters. Neither source provides a justified equivalence margin. See [the quantitative review](SECOND_REVIEW.md).|
|Behavior and associations|Secondary measures include speech in noise and both digit spans. The objectives anticipate P3 correlations.|The paper reports both tasks, response time, accuracy and several correlations (pp. 2–5, 12).|The tasks align. The secondary list does not enumerate response time, accuracy, subgroup analyses, test families or a prediction-validation procedure. Listing differences alone cannot establish selective reporting.|

The registry specifies broad scalp regions. Its record lists neither a protocol nor a statistical analysis plan among attached outputs. We found no attached analysis plan fixing FCz and Pz, the 350–650 ms peak window, the ±10 ms averaging rule, the exact between-response contrast, missing-value decisions or a multiplicity procedure. The paper refers to a prespecified analysis on p. 4 and cites both prior evidence and visual inspection on p. 11. A dated protocol, analysis plan and changes relative to it could distinguish prior choices from later refinements. Registration alone cannot make the [audit's added tests](PROTOCOL.md) confirmatory.

## Sample, scope and access

- **Denominators.** The registry's HTML eligibility section gives 53 for the target at registration and 53 for final enrolment. Its PDF prints the final count and describes 25 CI and 28 NH children. The article reports 56 recruited and three CI exclusions, leaving the same 53 (p. 9). The late target cannot independently verify a prospective power calculation. These counts also cannot resolve the [endpoint-specific denominators](ERP_AUDIT.md).
- **Age.** The registry summary, design and structured age limit give 7–13 years. Its CI inclusion text extends to 14 (pp. 1, 3–4). The article reports 7.04–13.26 years (p. 9). A child aged 13.26 years is 13 in completed years. The age convention and eligibility time point must be known before inferring an exception.
- **Other selection criteria.** The registry requires at least four years of CI experience. The [supplementary duration range](verification/sources.txt) starts at 5.48 years, compatible if the definitions match. The article specifies implantation before 3.5 years, aided hearing thresholds of 20–30 dB HL, word recognition above 75% in quiet, oral communication, mainstream schooling and medium or high socioeconomic status. These details are absent from the registry's CI inclusion list. They limit generalization to other implant users. Both sources describe group matching without specifying individual pairs.
- **Support.** The registry names the University of Haifa as funder and Hadassah as sponsor (pp. 5–6). The article reports no external funding (p. 14). Institutional support could satisfy both descriptions.
- **Data sharing.** Article p. 12 directs further inquiries to the authors. Registry p. 6 describes a research-only request route for de-identified ERP recordings, behavioral scores and demographic data for five years from publication, subject to ethics requirements. It does not establish availability of raw continuous EEG, analysis code or the exact case masks. We made no request and cannot verify access in practice.

## Verification and limits

Checked on 25 December 2026 using indexed versions of the registry HTML and six-page PDF. Direct PDF and HTML retrieval returned HTTP 503 from the publisher, so no registry PDF hash is claimed. The [Crossref record for the registration DOI](https://api.crossref.org/works/10.1186/ISRCTN14072313) confirms the identifier and title. Its creation and publication dates both read 17 April 2025. The downloaded metadata snapshot had SHA-256 `be5017909f29155a8275eb4ced9e04375e687eb686e3ef192ba3378654f7be2b`. Metadata can change. This check dates the DOI record only.

The [checker](analysis/registry.py) reads 18 manually transcribed registry fields and ten article fields. Run `python -B analysis/registry.py` for the chronology, internal checks and three negative controls. Append the [pinned article XML](DATA.md) path to extract and compare all ten article fields as in the [verification log](verification/registry.txt). Registry transcription and interpretation still require reading the linked record. The displayed last-edit field cannot substitute for a full version history.
