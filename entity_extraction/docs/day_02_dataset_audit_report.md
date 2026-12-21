# Day 2 — Dataset Separation, Schema and Annotation Quality Audit

**Project:** US Health Insurance Entity Extraction  
**Audit dates:** 2026-12-14 to 2026-12-15  
**Status:** Structural audit passed; semantic review substantially completed; senior approval and unresolved annotation decisions pending.

## 1. Objective

Separate the 5,000 raw records by schema, verify structural integrity, inspect existing processed datasets, audit annotation quality against source text, identify unsupported or ambiguous values, and document required corrections without modifying original raw data.

## 2. Original Dataset Inventory

- Primary batch files: 67
- Total canonical raw records: 5,000
- First available ID: ENT00021
- Last available ID: ENT05050
- Canonical duplicate record IDs: 0
- Missing IDs: ENT00896–ENT00925 (30 IDs)
- Exact duplicate input text groups: 0
- Four annotation-signature groups involving 234 records were investigated; reviewed examples had different source narratives and were not confirmed as duplicates.

### 2.1 Missing ID Investigation

The missing range was investigated using the available batch files, backup files and conversion copies.

Verified adjacent batches:

- Batch 011: ENT00746–ENT00820 (75 records)
- Batch 012: ENT00821–ENT00895 (75 records)
- Batch 013: ENT00926–ENT01000 (75 records)
- Batch 014: ENT01001–ENT01075 (75 records)

Files inspected included the Batch 011 backup, Batch 012 original, Batch 013 original and converted copy, and Batch 014 original.

A targeted search across the data folder found no actual source records for the missing IDs. ENT00896 and ENT00925 appeared only as references in audit report files. A further limited search of backup, converted and relevant batch files found no recoverable records.

The full-project search was interrupted due to execution time and is not considered a completed search.

**Recovery result: 0 of 30 records recovered.**

The 30 IDs remain an unrecovered gap. No records will be fabricated, renumbered or inferred to fill this gap. The original canonical dataset remains unchanged.

Additional backup and conversion files were preserved separately. Duplicate IDs in those additional files were excluded from the canonical 5,000-record audit.
## 3. Schema Separation

| Category | Records | Status |
|---|---:|---|
| OLD schema | 2,150 | Separated |
| NEW schema | 2,775 | Separated |
| B013 quarantine | 75 | Isolated |
| Total | 5,000 | Accounted for |

The 75 B013 records use a different P&C structure and must not be forced into either standard schema.

OLD schema fields include:
- company_name
- toi
- sub_toi

NEW schema fields include:
- carrier
- toi_code
- sub_toi_code

Both schemas contain 13 fields, but their definitions and naming differ. The canonical schema remains unconfirmed pending senior approval.

## 4. Structural Validation

All separated files passed JSON syntax validation.

| Dataset | Records | Invalid JSON |
|---|---:|---:|
| OLD | 2,150 | 0 |
| NEW | 2,775 | 0 |
| B013 | 75 | 0 |

Schema integrity:
- OLD wrong-key records: 0
- OLD non-string values: 0
- NEW wrong-key records: 0
- NEW non-string values: 0

Encoding audit:
- 15 records contained mojibake dash characters.
- Corrected copies were created separately.
- Original files were preserved.
- No remaining dash mojibake was found in the corrected copies.

B013 remains quarantined because its structure differs from the standard entities-object format.

## 5. Existing Processed Datasets

The following files were inspected and preserved:

- `entity_dataset_combined.jsonl`: 425 records
- `entity_dataset_qwen_sft.jsonl`: 425 records

The existing Qwen SFT dataset uses chat-formatted JSONL with system, user, and assistant messages.

The existing converter:
- Reads only the 425-record combined dataset.
- Uses the OLD schema system prompt.
- Uses the Qwen/Qwen2.5-1.5B-Instruct tokenizer.
- Applies the tokenizer chat template.
- Writes to the existing Qwen SFT output path.

The converter must not be run against the new 5,000-record pipeline without updating the input, schema, split protection, and output destination.

## 6. Configuration and Schema Audit

The following configuration files currently define the OLD schema:

1. `configs/entity_schema.json`
2. `configs/entity_extraction_system_prompt.txt`
3. `configs/annotation_guidelines.md`
4. `configs/entity_coverage_plan.md`

The OLD and NEW schema naming differences have been documented.

No approved migration mapping between `company_name` and `carrier`, `toi` and `toi_code`, or `sub_toi` and `sub_toi_code` has been established.

The canonical schema remains unconfirmed. No automatic schema migration was performed.

## 7. Annotation Quality Audit — OLD Schema

### 7.1 Carrier and jurisdiction

- Empty company_name values: 224
- Empty jurisdiction values: 245
- Five populated jurisdiction values require clarification because state abbreviations appear in filing or tracking identifiers rather than as exact source-text state names.
- Eight empty company_name candidates were inspected; no carrier name was explicitly available.
- No confirmed carrier hallucination was identified in the exact source-text screening.

### 7.2 Product and product_type

- Empty product values: 444
- Empty product_type values: 759
- One empty product_type candidate, ENT00399, explicitly contains Personal Coverage; proposed value: Personal.
- One empty jurisdiction candidate, ENT01235, explicitly identifies Maine; proposed value: Maine.
- 1,391 records have populated product_type values.

Product-type semantic screening:
- 164 populated records were identified as screening candidates.
- 48 records without direct Personal/Commercial keywords received manual source review.
- Five of those records contained Personal-line wording.
- Forty-three contained Group or Group Health wording.
- Two cross-classification candidates were investigated:
  - ENT00375: likely valid Commercial classification; Personal Property is a coverage term within Commercial Property.
  - ENT01751: conflicting Personal Comprehensive Major Medical wording and Small Group TOI classification; senior clarification required.

These are classification review findings, not authorization for automatic changes.

### 7.3 Filing identifiers

OLD identifier distribution:
- Both filing_id and state_tracking_number empty: 393
- Filing ID only: 939
- State Tracking Number only: 171
- Both populated: 647

Explicit missing-identifier screens:
- 39 records were screened for possible missing filing IDs; all reviewed candidates explicitly lacked a filing ID.
- 50 state-tracking candidates were reviewed; source text explicitly indicated that the state tracking number was not assigned, recorded, listed, or provided.
- 72 generic tracking identifier candidates were reviewed.
- Ten records had one or both identifier fields empty despite generic tracking wording.

Generic tracking wording is not consistently mapped. SERFF tracking identifiers and generic tracking references require an approved extraction rule.

No automatic identifier corrections were performed.

### 7.4 Filing type

- Populated filing_type values: 1,579
- Empty filing_type values: 571
- Populated source-review records: 1,579
- Confirmed unsupported populated values in the source screen: 0
- Empty-field keyword candidates manually reviewed: 25

Equivalent filing-type combinations use inconsistent separators and ordering.

A normalization proposal was prepared:
- Form
- Rate
- Rule
- Form, Rate
- Form, Rule
- Rate, Rule
- Form, Rate, Rule

A total of 536 populated values require formatting/order normalization. The proposed normalization remains subject to senior approval.

### 7.5 Filing status

- Populated filing_status values: 1,434
- Empty filing_status values: 716
- All 1,434 populated values passed the broader source-semantic review.
- 298 empty-status keyword candidates were screened.
- 296 candidates contained submission-related wording and may require a Pending extraction rule.
- Two candidates were unrelated uses of approved wording.
- 418 empty-status records had no keyword match in that screen.

The 296 records are potential missing annotations, not confirmed corrections. No automatic status changes were made.

### 7.6 Dates

OLD date audit:
- Invalid date formats: 0
- Records with at least one empty date field: 1,771
- Empty submission_date: 721
- Empty requested_effective_date: 1,117
- Empty disposition_date: 1,190

Reviewed candidate groups:
- Submission date: 18 candidates reviewed; two strong explicit candidates and three requiring clarification.
- Requested effective date: five close-match candidates reviewed; no correction identified.
- Disposition date: 31 candidates reviewed; 28 contained explicit outcome-date evidence and three had no explicit disposition date.

These candidate screens do not establish that every empty date field is correct. No original OLD date values were changed.

### 7.7 TOI and Sub-TOI

- Populated OLD TOI/Sub-TOI values checked: 2,047
- Exact source-text matches: 2,047
- Review candidates from exact-match screening: 0
- Nine records had populated Sub-TOI but empty TOI; all nine were manually reviewed and did not explicitly state a parent TOI.
- Fifteen records with empty Sub-TOI and explicit Sub-TOI wording were reviewed.
- ENT00191 explicitly stated Sub-TOI HO-6; proposed correction: HO-6.
- The remaining 14 explicitly indicated no Sub-TOI.

Parent TOI values must not be inferred from Sub-TOI descriptions without an approved rule.

## 8. Annotation Quality Audit — NEW Schema

### 8.1 Carrier, jurisdiction and product

- Empty carrier values: 86
- Empty jurisdiction values: 54
- Empty product values: 176
- Empty product_type values: 880

Product text variation review:
- 21 potential text variations were manually reviewed and found source-supported.
- 67 empty-product keyword candidates were reviewed.
- Market/category wording such as Medicaid, Marketplace, Medicare Supplement, Small Group and Large Group requires an approved product extraction rule.

Product-type review:
- Populated product_type values: 1,895
- Empty product_type values: 880
- 1,848 populated values passed the keyword support screen.
- 47 records were flagged for classification review:
  - Medicaid: 20
  - Marketplace: 16
  - Group or Employer: 10
  - Notice or Informational: 1

The 880 empty product_type records were saved for review. Keyword categories are not confirmed corrections.

### 8.2 Filing identifiers and filing type

- Explicit filing ID candidates with empty annotations were reviewed.
- Generic tracking identifier ambiguity remains subject to an approved extraction rule.
- Filing type and identifier normalization must not be applied without senior approval.

### 8.3 Filing status

NEW schema status values include extended categories beyond Approved, Pending, Rejected and Withdrawn.

Reviewed source-supported status groups include Accepted, Accepted for Filing, Disapproved, Filed, Under Review, Pending Review, Acknowledged, Assigned to Analyst, Awaiting Response, Pending Objection, Objection Issued and other source-specific statuses.

A total of 124 records annotated Rejected have source wording Disapproved. These require a senior decision on status normalization.

All 178 empty NEW filing_status records were reviewed. No confirmed missing filing-status correction was identified.

### 8.4 Dates

NEW date-format checks:
- Submission date: 2,473 populated, 302 empty, 0 invalid formats.
- Requested effective date: 2,312 populated, 463 empty, 0 invalid formats.
- Disposition date: 1,293 populated, 1,482 empty.

Submission date:
- 40 potential source-format mismatches were reviewed; no confirmed mismatch.
- 44 empty-date keyword candidates were reviewed.
- One record, ENT04348, requires clarification about whether its filing date represents the submission date.

Requested effective date:
- 19 potential source-format mismatches were reviewed; all were source-supported.
- 139 empty-date keyword candidates were reviewed; no correction was identified.

Disposition date:
- 42 records with outcome status and empty disposition date were reviewed.
- ENT02286 explicitly states approval as of 2026-04-02.
- A separate reviewed copy was corrected to `disposition_date = 2026-04-02`.
- The remaining 41 records had no explicit disposition date.

Chronology checks identified seven disposition dates later than requested effective dates. All seven were verified against source text and retained.

### 8.5 TOI and Sub-TOI codes

- 56 records initially had populated Sub-TOI code and empty TOI code.
- 44 contained an explicit parent TOI code in source text.
- These 44 values were corrected in a separate reviewed copy.
- Twelve records remained without explicit parent TOI code and were left unchanged.
- Final reviewed-copy validation: 2,775 records, 2,775 unique IDs, 0 TOI/Sub-TOI prefix mismatches.

No parent code was inferred from a Sub-TOI code.

## 9. Reviewed Copies and Audit Evidence

Original raw files and initial separated files were preserved.

Separate reviewed copies include:
- `old_schema_records_corrected.jsonl`
- `new_schema_records_corrected.jsonl`
- `b013_quarantine_corrected.jsonl`
- `new_schema_records_reviewed.jsonl`
- `new_schema_toi_reviewed.jsonl`

The NEW reviewed copy contains the explicit disposition-date correction for ENT02286.

The NEW TOI reviewed copy contains 44 source-supported parent TOI code corrections.

No final OLD consolidated corrected dataset has been approved. Proposed OLD corrections remain in review evidence until the applicable extraction rules are confirmed.

Audit evidence is stored under `entity_extraction/data/audit/encoding_review/`.

The manual review log contains 19 entries, including aggregate review records and unresolved decisions.

## 10. Outstanding Internal Decisions and Risks

The following items require internal resolution using source evidence, documented annotation rules and dataset consistency checks. They are not automatically senior-approval dependencies.

1. Finalize the canonical schema based on the actual OLD, NEW and B013 structures and intended model requirements.
2. Preserve the 30 unrecovered IDs as a documented dataset gap; do not fabricate or renumber records.
3. Define and document OLD/NEW field mapping, including semantic differences and any information loss.
4. Finalize product_type rules for Personal, Commercial, Marketplace, Medicaid and Group classifications.
5. Resolve the ENT01751 classification conflict using source evidence and a documented rule.
6. Decide whether filing-type combination normalization is appropriate and document the chosen representation.
7. Define filing-status handling, including the distinction between Disapproved and Rejected.
8. Define generic tracking identifier extraction rules.
9. Resolve jurisdiction abbreviations appearing in identifiers using explicit source evidence.
10. Review remaining empty-value candidates and distinguish valid blanks from missing annotations.
11. Complete final hallucination and unclear-annotation review.
12. Identify the 700–800 ground-truth records within the 5,000-record dataset.
13. Define training, validation and evaluation splits without record or source-group leakage.
14. Update and validate the Qwen conversion pipeline against the finalized schema and reviewed dataset.

## 11. Senior Approval Checkpoint

The explicit senior approval gate is the model-specific JSONL format and representative samples before training.

The project team must:

- Prepare 3–4 representative records in the Qwen-specific chat-formatted JSONL structure.
- Include the system extraction instructions, original source text in the user message, and expected structured JSON output in the assistant message.
- Share the samples using synthetic or reviewed data only.
- Obtain senior confirmation of the Qwen-specific format before starting model training.

Earlier senior feedback on the extraction content samples should be retained as historical feedback. It does not replace confirmation of the new model-specific Qwen JSONL format.

Confidential or non-public company information must not be shared.

Internal schema, annotation, audit and dataset decisions will be resolved by the project team using source evidence and documented rules; they should not be treated as senior-approval requirements unless the senior explicitly requests them.
## 12. Day 2 Conclusion

The 5,000 canonical raw records have been accounted for and separated into OLD schema, NEW schema and B013 quarantine files.

Structural validation passed for the separated datasets. Source-text audits have covered key entity fields, identifiers, filing types, statuses, dates and TOI/Sub-TOI values. Reviewed copies and audit evidence have been preserved separately.

Several source-supported corrections were made only in reviewed copies. Other findings remain pending senior decisions, particularly schema mapping, product classification, status normalization and generic tracking identifier rules.

**This audit does not certify that all 5,000 records are semantically correct or training-ready.**

No schema migration, record fabrication, model training or overwrite of original raw batch files was performed.

**Next phase:** Finalize annotation guidelines, resolve outstanding senior decisions, complete remaining review checks, and validate the final corrected dataset before training preparation.