# Day 2 — Annotation Quality Report



**Project:** US Health Insurance Entity Extraction  

**Audit period:** 2026-12-14 to 2026-12-15  

**Status:** Semantic annotation review substantially completed; remaining certification and downstream decisions tracked separately.



## 1. Objective



Evaluate annotation quality across the separated OLD-schema, NEW-schema, and B013 quarantine datasets.



The audit covered source support, missing values, entity consistency, identifier distinctions, filing type and status semantics, date extraction, TOI/Sub-TOI classification, encoding anomalies, and ambiguous annotations.



Automated keyword matches were treated as screening candidates, not confirmed errors. Corrections were made only in separate reviewed copies where source evidence was explicit.



## 2. Dataset Scope



| Partition | Records | Audit treatment |

|---|---:|---|

| OLD schema | 2,150 | Separate OLD-schema review |

| NEW schema | 2,775 | Separate NEW-schema review |

| B013 quarantine | 75 | Kept separate pending schema decision |

| **Total** | **5,000** | **All records accounted for** |



All three partitions passed their applicable structural validation. The OLD and NEW datasets passed exact key and string-value checks. B013 passed its separate quarantine integrity checks.



## 3. Encoding and Source Integrity



- 15 records contained mojibake dash characters.

- Separate corrected copies were created for the affected partitions.

- The encoding repair log was retained.

- JSON parsing, record IDs, and dash encoding were rechecked.

- ENT03709 contains the wording anomaly `disproved—rather`; only the dash encoding was repaired. The unusual wording remains pending manual review.

- No source wording was silently rewritten as part of the encoding repair.



## 4. OLD-Schema Annotation Quality



### 4.1 Carrier and jurisdiction



- Empty `company_name`: 224.

- Empty `jurisdiction`: 245.

- Five populated jurisdiction values were flagged because the source supported the state through an abbreviation in a filing or tracking identifier rather than an exact state-name mention.

- Eight empty carrier candidates were reviewed; the source did not identify a company name.

- No automatic jurisdiction or carrier inference was applied.



The five jurisdiction cases remain unchanged. Any future extraction rule will be documented internally and applied only when supported by explicit source evidence.



### 4.2 Product and product type



- Populated `product_type`: 1,391.

- Empty `product_type`: 759.

- A source-supported missing product-type candidate was identified:

&#x20; - ENT00399 — source explicitly contains “BadgerHome Personal Coverage”; proposed value: `Personal`.

- A 164-record semantic screening set was reviewed.

- 48 records without direct Personal/Commercial wording received additional manual review.

- ENT01751 has a genuine unresolved classification conflict: source wording refers to Personal Comprehensive Major Medical, while its TOI/Sub-TOI classification indicates Small Group.

- ENT00375 was also screened; its Commercial annotation appears supported by the source context.



For product:

- 444 OLD records have an empty product field.

- The narrow named-product keyword screen found no additional candidates.

- Empty product values were not automatically populated from TOI or Sub-TOI.



The broad meaning of market categories and product types still requires an approved classification policy.



### 4.3 Filing ID and state tracking number



- Filing ID only: 939.

- State tracking number only: 171.

- Both populated: 647.

- Both empty: 393.



Additional review:

- 39 records with an empty filing ID and explicit filing-ID wording were reviewed; source wording confirmed the ID was not assigned, listed, recorded, or provided.

- 50 records with empty state tracking numbers and explicit state-tracking wording were reviewed; source wording confirmed the number was absent.

- 72 generic tracking-reference candidates were screened.

- Ten records had one or both identifier fields empty despite generic tracking wording.



The 10 generic tracking cases remain unresolved. Preserve the original fields; do not infer SERFF or state tracking identifiers without explicit source evidence.



### 4.4 Filing type



- Populated filing types: 1,579.

- Empty filing types: 571.

- 1,579 populated values were compared with source text.

- Two apparent keyword mismatches were manually reviewed and found to be source-supported plural wording.

- 25 empty-field keyword candidates were reviewed.

- Six candidates contained explicit filing-type evidence.

- A normalization proposal groups populated values into seven canonical combinations; 536 records require formatting or ordering normalization.



No bulk filing-type normalization was applied. The seven canonical filing-type combinations are an internal normalization proposal. Preserve original filing-type values until the project normalization rules are documented and validated.



### 4.5 Filing status



- Populated filing statuses: 1,434.

- Empty filing statuses: 716.

- All 1,434 populated values passed the broader source-semantic review.

- 298 empty-status keyword candidates were screened:

&#x20; - 296 had submission-related wording that may support a Pending classification.

&#x20; - 2 were unrelated general references.

- 418 empty-status records had no matching keyword in the screen.



The 296 candidates are not automatically confirmed corrections. The remaining empty values were not all individually reviewed.



### 4.6 Dates



OLD-schema date audit:



| Date field | Empty values |

|---|---:|

| submission_date | 721 |

| requested_effective_date | 1,117 |

| disposition_date | 1,190 |



- 0 invalid date formats were found among populated date values.

- 18 empty submission-date candidates with nearby date evidence were manually reviewed. Two had strong explicit submission-date evidence; three require clarification; the other 13 did not establish a submission date.

- Five requested-effective-date candidates with nearby date evidence were reviewed; no correction was identified.

- 31 disposition-date candidates with nearby date evidence were reviewed:

&#x20; - 28 had explicit outcome/closure date evidence.

&#x20; - 3 did not establish a disposition date.



No OLD source JSONL date values were changed. The remaining empty date values were not all individually reviewed.



### 4.7 TOI and Sub-TOI



- 2,047 populated OLD TOI/Sub-TOI values passed exact source-text matching.

- Ten empty TOI candidates mentioning classification wording were reviewed; they only established Sub-TOI information.

- Fifteen empty Sub-TOI candidates were reviewed:

&#x20; - ENT00191 explicitly identifies Sub-TOI `HO-6`.

&#x20; - The other 14 explicitly indicate no Sub-TOI.

- Nine records with populated Sub-TOI and empty TOI were reviewed; the source did not explicitly state a parent TOI.



ENT00191 remains a source-supported correction candidate for separate review. Do not derive parent TOI from Sub-TOI without explicit source evidence or an approved reference table.



## 5. NEW-Schema Annotation Quality



### 5.1 Carrier and product



- Empty `carrier`: 86.

- Empty `jurisdiction`: 54.

- Empty `product`: 176.

- Empty `product_type`: 880.

- 21 product wording-variation candidates were manually reviewed and found source-supported.

- 47 populated product-type candidates require classification review.

- 880 empty product-type records were screened and grouped for review; category heuristics are not sufficient to automatically assign values.



Broad categories such as Medicaid, Marketplace, Individual Market, and Group/Employer require an approved classification rule.



### 5.2 Filing status



- NEW-schema statuses include distinctions beyond the OLD four-category taxonomy.

- 124 records annotated `Rejected` have source wording `Disapproved`.

- This is an internal normalization-policy decision. Preserve the original Disapproved values; no bulk conversion was applied.

- All 178 empty filing-status records were reviewed; no correction was identified.



Other source-supported NEW-schema status values were checked against their corresponding source wording. The extended status vocabulary must be preserved until its normalization policy is approved.



### 5.3 Dates



| Date field | Populated | Empty | Invalid formats |

|---|---:|---:|---:|

| submission_date | 2,473 | 302 | 0 |

| requested_effective_date | 2,312 | 463 | 0 |



- 40 submission-date mismatch candidates were reviewed; all were supported by natural-language or slash-format source dates.

- 44 empty submission-date keyword candidates were reviewed. ENT04348 requires clarification because the source distinguishes acknowledgment and filing dates.

- 19 requested-effective-date mismatch candidates were reviewed; all were source-supported.

- 139 empty requested-effective-date keyword candidates were reviewed; no correction was identified.



Disposition date:

- 42 outcome records with an empty disposition date were reviewed.

- ENT02286 explicitly supports `2026-04-02`; this correction was made in the separate reviewed copy.

- The other 41 records did not establish an explicit disposition date.

- Seven disposition dates later than requested effective dates were individually checked and found source-supported.



### 5.4 TOI and Sub-TOI codes



- 44 records had an explicitly stated parent TOI code missing from `toi_code`.

- Those 44 values were corrected in `new_schema_toi_reviewed.jsonl`.

- 12 records still have a Sub-TOI code but no explicit parent TOI code.

- Those 12 were reviewed and left empty because the source did not state the parent code.



No parent TOI was inferred from a Sub-TOI code.



## 6. Reviewed-Copy Corrections



The following source-supported corrections exist in separate reviewed copies:



| Correction | Records | Reviewed copy |

|---|---:|---|

| NEW disposition date | 1 | `new_schema_records_reviewed.jsonl` |

| NEW parent TOI code | 44 | `new_schema_toi_reviewed.jsonl` |



These reviewed copies passed structural validation.



The original raw dataset files were preserved. These changes remain separate from the canonical raw dataset. Review and validate them internally before any canonical dataset finalization.



## 7. Manual Review Log Summary

The review log contains 19 issue entries. These entries are an audit inventory, not 19 confirmed annotation errors.

Resolved or source-supported findings:
- ENT02286: source explicitly supports disposition date 2026-04-02; correction exists in the separate reviewed copy.
- ENT00985 and ENT00992: EFFECTIVE_DATE should be 2026-07-15; offsets already point to the correct source text. Proposed corrections remain in the separate manual review log.
- 44 NEW records: explicit parent TOI values were corrected in the separate reviewed copy.
- 12 NEW records with Sub-TOI but no explicit parent TOI remain unchanged.
- Seven later-than-effective disposition-date cases were source-supported.

Items requiring continued internal review:
- ENT03709 source wording anomaly.
- ENT01751 product-type conflict.
- ENT04348 acknowledgment-date versus filing-date ambiguity.
- ENT00191 possible Sub-TOI correction.
- Ten generic tracking identifier cases.
- Three OLD submission-date candidates requiring clarification.
- Remaining product-type classification candidates and incomplete empty-field reviews.

Preserve source wording and original annotations where evidence is ambiguous. Do not treat screening candidates as confirmed errors.
## 8. Important Limitations



- A keyword match is a candidate for review, not proof of an annotation error.

- Empty fields are not automatically wrong.

- Not every empty value across all 5,000 records received individual manual inspection.

- Some audit screens were narrow heuristics and may not detect every possible semantic issue.

- OLD and NEW schema mappings have not been approved.

- B013 remains quarantined and has not been merged into either schema.

- Proposed normalization and reviewed-copy corrections are not equivalent to senior approval.



## 9. Pending Decisions and Actions

Internal project actions:
1. Keep OLD and NEW schemas separate unless a lossless, evidence-backed conversion specification is established.
2. Resolve ENT01751 and other product-type ambiguities using explicit source evidence; preserve unresolved values.
3. Document internal rules for generic tracking identifiers and jurisdiction extraction. Do not infer missing identifiers or jurisdiction.
4. Document filing-type normalization while preserving original values.
5. Preserve original NEW filing statuses, including Disapproved. Keep normalized groupings separate.
6. Continue product and product-type review. Do not assign broad market categories from product names or TOI/Sub-TOI alone.
7. Do not derive parent TOI from Sub-TOI without explicit evidence or a validated reference table.
8. Review ENT03709, ENT04348, ENT00191, and other unresolved record-level candidates.
9. Validate separate reviewed copies before considering any changes to a finalized dataset.
10. Complete ground-truth selection, manual verification, and grouped train/validation/evaluation split planning.

Explicit senior checkpoint before training:
- Confirm the Qwen-specific training JSONL format.
- Send 3–4 representative Qwen-formatted records for senior review and confirmation.

No training-readiness or gold-dataset certification is claimed by this audit report.

## 10. Conclusion

The Day 2 dataset audit and its documentation have been completed to the extent described in this report. OLD, NEW, and B013 schemas remain separately identified. Source-supported corrections are isolated in reviewed copies, and the original raw dataset has been preserved.

Internal schema, annotation, and normalization decisions are not being treated as blanket senior-approval dependencies. Ambiguous records and incomplete annotation coverage remain explicitly documented for continued internal review.

**Day 2 audit documentation: CLOSED.**

**Annotation certification and ground-truth finalization: NOT YET COMPLETE.**

Before model training, the Qwen-specific JSONL format and 3–4 representative formatted samples must receive the senior's confirmation. This report does not claim that every field in all 5,000 records has been individually verified.


