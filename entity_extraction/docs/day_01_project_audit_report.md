\# Entity Extraction — Day 1 Project Audit Report



\## 1. Dataset Inventory



\- Total records across B001–B067: 5,000

\- OLD schema records (B001–B030): 2,150

\- NEW schema records (B031–B067): 2,775

\- B013 quarantined records: 75

\- Supported OLD + NEW schema records: 4,925

\- Invalid JSON lines found in the initial inventory scan: 0



\## 2. Schema Findings



Two different 13-field schemas exist.



\*\*OLD schema (B001–B030):\*\*

\- jurisdiction

\- product

\- product\_type

\- company\_name

\- filing\_id

\- filing\_type

\- filing\_status

\- toi

\- sub\_toi

\- submission\_date

\- requested\_effective\_date

\- disposition\_date

\- state\_tracking\_number



\*\*NEW schema (B031–B067):\*\*

\- carrier

\- jurisdiction

\- product

\- product\_type

\- filing\_id

\- state\_tracking\_number

\- filing\_type

\- filing\_status

\- submission\_date

\- requested\_effective\_date

\- disposition\_date

\- toi\_code

\- sub\_toi\_code



Both contain 13 fields, but their field names differ. The final canonical schema has not yet been confirmed by senior approval.



\## 3. Exceptions



\- B013 contains 75 records in a different structure and is quarantined.

\- IDs ENT00896–ENT00925 (30 IDs) were not found in the checked source files or backups.

\- These missing IDs must not be fabricated or silently renumbered.

\- The 20-record pilot remains separate.

\- Existing 425-record combined dataset is preserved separately.



\## 4. Existing Dataset and Training Files



\- Existing combined dataset: 425 records from B001–B006.

\- Existing Qwen SFT dataset: 425 records.

\- Existing Qwen conversion uses the OLD schema and old system prompt.

\- Existing files will not be overwritten during this audit.

\- The earlier 425-record review does not establish quality approval for all 5,000 records.



\## 5. Validation Script Updates



\- Structural validator now supports both OLD and NEW schemas.

\- Annotation checker now supports both schemas.

\- Representative checks passed for B001, B030 and B067.

\- Pilot structural and annotation checks passed.

\- B013 correctly fails the standard entity-object validation and remains quarantined.

\- Annotation warnings require manual review; zero automated errors do not prove semantic correctness.

\- Full semantic verification of all records remains pending.



\## 6. Dataset Plan



\- Overall target: 5,000 records.

\- Ground-truth subset: 700–800 records, included within the total.

\- Ground-truth records must not be used for training.

\- Training, validation and evaluation separation must prevent duplicate and template leakage.

\- Ground-truth labels require manual verification.

\- Target F1-score of 93–95% is an experimental goal, not a guarantee.



\## 7. Senior Approval Requirements



Before final consolidation and training:



1\. Confirm the canonical schema and OLD-to-NEW field mapping.

2\. Confirm the treatment of quarantined and missing records.

3\. Confirm the ground-truth evaluation split and usage.

4\. Prepare model-specific Qwen SFT examples.

5\. Present 3–4 sample records and obtain the required senior approval before training.



The previously reviewed 425-record dataset remains preserved with its existing review history.



\## 8. Audit Conclusion



The initial project audit identified multiple schema versions, quarantined records, missing IDs and existing training-format limitations.



Representative structural and annotation checks have passed, but full semantic verification, schema confirmation and senior approval remain necessary.



No model training or final dataset acceptance is authorized by this audit.



\*\*Status: Day 1 audit findings documented. Consolidation is the next planned phase after resolving the schema and exception-handling decisions.\*\*

