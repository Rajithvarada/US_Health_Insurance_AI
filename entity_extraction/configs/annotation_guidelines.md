# Entity Extraction Annotation Guidelines



**Project:** US Health Insurance Entity Extraction  

**Version:** Day 2 audit update  

**Date:** 2026-12-15  

**Status:** Working guidelines — pending senior approval for unresolved schema and normalization decisions.



## 1. General Rules



- Extract only information explicitly supported by the source text.

- Never guess, infer, or invent entity values.

- Preserve the meaning of the original source text.

- Use an empty string (`""`) when an entity is absent or cannot be established from the source.

- All entity values must be strings.

- Preserve record IDs and source text.

- Do not silently change original raw records.

- Keep OLD-schema and NEW-schema records separate until an approved mapping is available.

- Do not merge or convert schema versions based on assumptions.



## 2. Schema Versions



### 2.1 OLD schema



The OLD schema contains these 13 keys:



1. `jurisdiction`

2. `product`

3. `product_type`

4. `company_name`

5. `filing_id`

6. `filing_type`

7. `filing_status`

8. `toi`

9. `sub_toi`

10. `submission_date`

11. `requested_effective_date`

12. `disposition_date`

13. `state_tracking_number`



### 2.2 NEW schema



The NEW schema contains these 13 keys:



1. `carrier`

2. `jurisdiction`

3. `product`

4. `product_type`

5. `filing_id`

6. `state_tracking_number`

7. `filing_type`

8. `filing_status`

9. `submission_date`

10. `requested_effective_date`

11. `disposition_date`

12. `toi_code`

13. `sub_toi_code`



**Important:** The OLD and NEW schemas use different field names for carrier/company and insurance classification. No final field mapping or canonical schema has been approved. Keep the original schema version identifiable throughout processing.



## 3. Entity Definitions and Extraction Rules



### 3.1 Jurisdiction



- Extract the state or jurisdiction explicitly supported by the source.

- Do not infer jurisdiction solely from an insurer's name or an unrelated location.

- Preserve the source-supported jurisdiction.

- State abbreviations appearing inside filing or tracking identifiers require an approved interpretation rule before being used to fill the jurisdiction field.

- Standardizing abbreviations to full state names requires an approved normalization rule.



### 3.2 Product



- Extract the explicitly identified insurance product or plan name.

- Do not automatically treat a broad market, program, or coverage category as a product name.

- Do not copy TOI or Sub-TOI values into the product field.

- Preserve meaningful source wording.

- If the source does not identify a product, use an empty string.



### 3.3 Product Type



- Extract a product category only when explicitly supported by the source.

- Examples include `Personal` and `Commercial`.

- Do not infer product type from a product name alone.

- Do not automatically derive Personal or Commercial from TOI, Sub-TOI, market terminology, or carrier identity.

- Broad categories such as Medicaid, Marketplace, Individual Market, Employer Group, and Small Group require an approved classification rule before normalization.

- Conflicting source evidence must be flagged for review rather than resolved by guessing.



### 3.4 Company / Carrier



- OLD schema: use `company_name`.

- NEW schema: use `carrier`.

- Extract the explicitly named insurance company or carrier.

- Do not treat an agency, regulator, department, broker, or administrator as the insurer without explicit support.

- Do not infer a carrier from a filing identifier.

- An empty carrier/company field is valid when the source does not identify the company.



### 3.5 Filing ID



- Extract an identifier explicitly identified as a filing ID or filing identifier.

- Preserve spelling, numbers, prefixes, and hyphens exactly.

- Do not automatically assign a generic tracking number or SERFF tracking reference to `filing_id`.

- Explicit filing ID wording should be distinguished from state tracking wording.

- Ambiguous generic tracking references require review under an approved identifier rule.



### 3.6 State Tracking Number



- Extract a number explicitly identified as a state tracking number or state-assigned tracking identifier.

- Preserve the original identifier exactly.

- Do not copy a filing ID into this field.

- Do not infer a state tracking number from a state abbreviation or filing identifier.

- Generic tracking references require an approved interpretation rule.



### 3.7 Filing Type



- Extract filing types explicitly supported by the source.

- Examples include `Rate`, `Form`, and `Rule`.

- Multiple filing types may be present in one record.

- Do not discard a filing type merely because it appears in a combined filing.

- Consistent ordering, separators, and canonical combinations require senior approval before bulk normalization.

- General mentions of rates, forms, or rules are not automatically filing-type evidence.



### 3.8 Filing Status



- Extract the status of the specific filing, not general wording elsewhere in the source.

- Distinguish actual filing outcomes from general references to approved policies, submitted documents, or internal company activities.

- OLD-schema existing normalized categories include `Pending`, `Approved`, `Rejected`, and `Withdrawn`.

- Existing OLD mapping includes `Submitted` and `Under Review` to `Pending`, `Disapproved` to `Rejected`.

- Apply these mappings only within the approved OLD-schema rules.

- NEW-schema source statuses include additional distinctions such as `Filed`, `Accepted for Filing`, `Acknowledged`, `Assigned to Analyst`, `Under Review`, and `Disapproved`.

- Do not force NEW-schema statuses into the OLD four-category taxonomy without senior approval.

- In particular, the NEW-schema distinction between `Rejected` and source wording `Disapproved` remains pending approval.

- Preserve source-supported distinctions until a normalization policy is approved.



### 3.9 TOI and Sub-TOI



- OLD schema uses `toi` and `sub_toi`.

- NEW schema uses `toi_code` and `sub_toi_code`.

- Extract classification names or codes only when explicitly supported by the source.

- Do not derive a parent TOI from a Sub-TOI code unless an approved reference mapping permits it.

- Do not derive a Sub-TOI from a parent TOI.

- Do not assume descriptive OLD classifications map directly to NEW codes.

- Any cross-version mapping requires an approved reference table.



### 3.10 Submission Date



- Extract the date on which the filing was submitted.

- Distinguish submission dates from approval, rejection, withdrawal, effective, and other event dates.

- Do not use another event date as the submission date.

- Normalize to `YYYY-MM-DD` only when the source date is unambiguous.

- If the date is ambiguous or not explicitly supported, use an empty string.



### 3.11 Requested Effective Date



- Extract the date on which the filing requests coverage, rates, or forms to become effective.

- Distinguish requested effective dates from submission and disposition dates.

- Do not assume a date mentioned elsewhere is the requested effective date.

- Do not infer a date from a general statement about when a policy or change takes effect.

- Normalize unambiguous dates to `YYYY-MM-DD`.



### 3.12 Disposition Date



- Extract the date an approval, rejection, withdrawal, or other filing disposition occurred, when explicitly supported.

- Do not substitute the submission date or requested effective date.

- A status alone does not establish a disposition date.

- Normalize unambiguous dates to `YYYY-MM-DD`.

- If no disposition date is explicitly available, use an empty string.



## 4. Normalization Rules



- Normalize state names only according to an approved jurisdiction standard.

- Normalize filing status only according to the approved rules for that schema version.

- Normalize filing types only after the allowed combinations and formatting are approved.

- Normalize unambiguous dates to `YYYY-MM-DD`.

- Preserve identifiers exactly, including prefixes, spelling, digits, and hyphens.

- Do not change source meaning during normalization.

- Do not automatically normalize OLD and NEW schema values into a common representation.



## 5. Missing Entity Rules



- Use an empty string (`""`) when an entity is not explicitly supported by the source.

- Do not infer missing company/carrier names, filing IDs, state tracking numbers, dates, products, or classifications.

- Do not use `null`, `None`, `N/A`, or `Not Available`.

- An empty field is not automatically an annotation error.

- Review possible missing values against the actual source wording before proposing a correction.



## 6. Ambiguity and Manual Review



Flag a record for review when:



- Filing ID and state tracking number cannot be distinguished.

- Generic tracking wording is used without a clear identifier type.

- Product type conflicts with source classification evidence.

- A broad market or program category may or may not qualify as a product or product type.

- Filing type combinations or separators are inconsistent.

- A filing status has a source meaning that does not fit the approved taxonomy.

- A Sub-TOI exists without an explicitly stated parent TOI.

- A date is present but its event meaning is unclear.

- The source contains contradictory, incomplete, or unclear wording.

- An entity value appears unsupported by the source.



For every proposed correction:



1. Record the record ID.

2. Record the relevant source phrase.

3. Record the original annotation.

4. Record the proposed correction and reason.

5. Validate the corrected record.

6. Keep the correction in a separate reviewed copy until approval.



## 7. Quality Validation



Every record must satisfy the following structural checks:



- Correct schema version and expected keys.

- All expected keys present exactly once.

- All entity values are strings.

- Source text is non-empty.

- Record ID is present and unique within the canonical dataset.

- JSONL records parse successfully.

- Dates follow the required format when populated.

- Identifiers preserve their source spelling.

- No unsupported entity values are introduced.



Semantic checks must additionally verify:



- Carrier/company and jurisdiction support.

- Product and product type support.

- Filing ID versus state tracking distinction.

- Filing type and filing status evidence.

- Submission, effective, and disposition date distinctions.

- TOI and Sub-TOI source support.

- Missing values and ambiguous annotations.

- Possible hallucinations and contradictions.



Automated keyword matches are screening candidates, not confirmed annotation errors. Review source text before changing an annotation.



## 8. Audit and Approval Controls



- Preserve original raw JSONL files.

- Store encoding repairs, proposed corrections, and reviewed copies separately.

- Maintain a manual review log for corrections and unresolved decisions.

- Record validation counts and audit outputs.

- Do not fabricate missing IDs or records.

- Do not merge schema versions without an approved mapping.

- Do not finalize the canonical schema or bulk normalization rules without senior approval.

- Obtain senior approval for the required sample records and model-specific training format before proceeding to training.

- Use only synthetic or reviewed data approved for sharing; do not disclose confidential or non-public information.



## 9. Pending Senior Decisions



The following decisions remain open and must not be silently assumed:



1. Final canonical schema and OLD-to-NEW field mapping.

2. Whether jurisdiction abbreviations inside identifiers can support jurisdiction extraction.

3. Product and product-type classification for broad market and program categories.

4. Filing ID versus generic SERFF or tracking identifier rules.

5. Canonical filing-type combinations and formatting.

6. NEW-schema status normalization, including `Disapproved` versus `Rejected`.

7. Whether any Sub-TOI codes may be used to derive parent TOI codes.

8. Resolution of the identified product-type contradiction and other logged ambiguous cases.

9. Approval of the reviewed sample records and Qwen-specific training data format.



**Until these decisions are approved, retain source-supported annotations, preserve schema separation, and keep proposed corrections in reviewed copies rather than overwriting original raw data.**

