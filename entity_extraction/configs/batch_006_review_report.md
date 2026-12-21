\# Batch 006 – Entity Extraction Review Report



\## 1. Batch Overview

\- Batch: 006

\- File: `entity\_batch\_006.jsonl`

\- Record count: 75

\- ID range: ENT00371–ENT00445

\- Data type: Synthetic practice data



\## 2. Structural Validation

\- Total records: 75

\- Unique IDs: 75

\- Duplicate IDs: 0

\- Validation errors: 0

\- Result: PASSED



\## 3. Annotation Quality Check

\- Records checked: 75

\- Errors: 0

\- Warnings: 19

\- All 19 warnings related to filing\_status were manually reviewed against source text.

\- All 19 status annotations were confirmed correct.

\- No annotation corrections required.

\- Result: PASSED



\## 4. Entity Distribution



| Entity | Populated | Absent |

|---|---:|---:|

| jurisdiction | 64 | 11 |

| product | 61 | 14 |

| product\_type | 0 | 75 |

| company\_name | 64 | 11 |

| filing\_id | 44 | 31 |

| filing\_type | 64 | 11 |

| filing\_status | 44 | 31 |

| toi | 64 | 11 |

| sub\_toi | 53 | 22 |

| submission\_date | 64 | 11 |

| requested\_effective\_date | 48 | 27 |

| disposition\_date | 32 | 43 |

| state\_tracking\_number | 19 | 56 |



Total populated entity values: 621



\## 5. Annotation Decisions

\- All product\_type values were kept empty because the source descriptions did not provide sufficiently explicit evidence under the current annotation guidelines.

\- Filing statuses were verified against their source wording, including "received approval", "withdrew filing", and "received rejection decision".

\- Entity values were retained only when supported by explicit source text.

\- Empty values were preserved for entities not supported by the input.



\## 6. Final Result

Batch 006 completed structural validation, automated annotation checks, manual review of all warnings, and entity distribution analysis.



No further annotation corrections were required.



Note: This is synthetic practice data. It is not authentic ground-truth data. The provisional entity schema and classification rules still require confirmation against the company's approved schema.

