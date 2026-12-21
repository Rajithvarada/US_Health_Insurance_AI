\# Batch 005 – Entity Extraction Dataset Review Report



\## 1. Batch Overview

\- Batch: 005

\- Record IDs: ENT00296–ENT00370

\- Total records: 75

\- Data type: Synthetic practice data

\- Entity schema: 13 predefined entities



\## 2. Structural Validation

\- Total records: 75

\- Unique IDs: 75

\- Duplicate IDs: 0

\- Validation errors: 0

\- Result: PASSED



\## 3. Annotation Quality Check

\- Records checked: 75

\- Errors: 0

\- Automated warnings: 13

\- Manual warning review: 13/13 verified

\- Result: PASSED



\### Warning Analysis

The checker flagged grammatical variations in filing status:

\- "withdrew" corresponds to "Withdrawn".

\- "received approval" corresponds to "Approved".



All 13 warnings were manually verified as semantically correct. No annotation changes were required for these warnings.



\## 4. Manual Annotation Corrections



The following records initially mapped generic tracking references to `state\_tracking\_number`:



\- ENT00303

\- ENT00310

\- ENT00318

\- ENT00323

\- ENT00331

\- ENT00337

\- ENT00342

\- ENT00351

\- ENT00357

\- ENT00363



Correction: Set `state\_tracking\_number` to an empty string because the source text did not explicitly identify the value as a State Tracking Number or STN.



All other entity values and source text were preserved.



Final structural validation and annotation checks passed after corrections.



\## 5. Entity Distribution



| Entity | Populated | Absent |

|---|---:|---:|

| jurisdiction | 62 | 13 |

| product | 34 | 41 |

| product\_type | 33 | 42 |

| company\_name | 69 | 6 |

| filing\_id | 57 | 18 |

| filing\_type | 41 | 34 |

| filing\_status | 40 | 35 |

| toi | 14 | 61 |

| sub\_toi | 6 | 69 |

| submission\_date | 34 | 41 |

| requested\_effective\_date | 16 | 59 |

| disposition\_date | 31 | 44 |

| state\_tracking\_number | 17 | 58 |



Total populated entity values: 454.



\## 6. Observations

\- Company name and jurisdiction have relatively high coverage.

\- TOI and Sub-TOI have lower coverage and need more examples in future batches.

\- Requested effective date also needs additional coverage.

\- Generic tracking labels must not be automatically treated as state tracking numbers.

\- Explicit evidence in the input text is required for entity extraction.



\## 7. Limitations

\- These records are synthetic practice examples, not authentic insurance filings.

\- Automated validation does not establish semantic correctness.

\- Manual review was performed against the provisional annotation guidelines.

\- The actual organization-specific entity schema and ground-truth evaluation rules must be confirmed separately.



\## 8. Final Result



Batch 005 completed with 75 structurally valid records, zero annotation errors, and all 13 automated warnings manually verified.



The batch is retained as synthetic practice data and is not designated as ground truth.

