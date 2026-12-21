# DAY 2 - INTERNAL DATASET DECISIONS

## 1. OLD and NEW schemas
Keep source schemas distinguishable. Do not perform lossy automatic conversion.
The company_name to carrier alias may be used only while preserving source
values and provenance. TOI and Sub-TOI text/code representations must not
be converted using guessed mappings.

## 2. B013 SPAN_LIST
Keep all 75 B013 records quarantined as a separate representation.
Do not automatically map SERFF_ID, TOI, LINE_OF_BUSINESS, NAIC_CODE,
CITY or EFFECTIVE_DATE spans into dictionary fields.
No promotion until a documented mapping and integrity validation exist.

## 3. Missing values and IDs
Empty values remain empty. Do not infer missing annotations.
The 30 unrecovered IDs remain documented gaps. Do not fabricate or renumber.

## 4. Filing status
Preserve original filing_status exactly.
Use a separate normalized grouping field.
Final outcomes: Approved, Accepted, Rejected, Disapproved, Withdrawn,
and qualified outcome variants.
Active workflow: Pending, Filed, Submitted, review, actuarial,
department, legal, carrier-response and objection stages.
Intake: Accepted for Filing and Acknowledged.
Other/unmapped: Informational Filing.
Retain qualifiers such as Approved with Conditions and
Approved with Modifications in the original status.

## 5. Dataset split plan
The evaluation subset is included within the 5,000-record target.
Reserve approximately 700-800 records for ground-truth evaluation.
Use the remaining approximately 4,200-4,300 for training and validation.
Perform grouped and stratified splitting after schema eligibility
and annotation checks. Prevent related-source leakage.

## 6. Senior approval
Senior approval is required for the Qwen-specific JSONL format and
3-4 representative formatted samples before training.
Internal audit, schema and annotation decisions are project decisions,
not pending senior approval.

## 7. Integrity
The original raw dataset remains unchanged.
Corrections and normalized outputs must be separate artifacts.
This addendum records internal decisions; it does not certify
all annotations or authorize model training.

## 8. Day 2 conclusion
Dataset inventory, structural validation, encoding review, status audit,
schema investigation and internal decision documentation are recorded.
Remaining implementation work includes canonical conversion,
annotation certification, ground-truth selection and split execution.
