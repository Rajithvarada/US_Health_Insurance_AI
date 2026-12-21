\# Combined Entity Extraction Dataset – Review Report



\## 1. Dataset Overview

\- Dataset file: `entity\_dataset\_combined.jsonl`

\- Location: `entity\_extraction/data/processed/`

\- Source batches: Batch 001–006

\- Total records: 425

\- Record ID range: ENT00021–ENT00445

\- Data type: Synthetic practice data

\- Entity schema: 13 predefined entities



\## 2. Structural Validation

\- Total records: 425

\- Unique IDs: 425

\- Duplicate IDs: 0

\- Validation errors: 0

\- IDs are sequential.

\- Result: PASSED



\## 3. Annotation Quality Check

\- Records checked: 425

\- Errors: 0

\- Automated warnings: 58

\- All 58 warnings were previously reviewed manually at individual batch level.

\- All warnings were confirmed as valid filing-status grammatical variations.

\- No additional annotation corrections required.

\- Result: PASSED



\## 4. Combined Entity Distribution



| Entity | Populated | Absent |

|---|---:|---:|

| jurisdiction | 327 | 98 |

| product | 200 | 225 |

| product\_type | 100 | 325 |

| company\_name | 379 | 46 |

| filing\_id | 325 | 100 |

| filing\_type | 241 | 184 |

| filing\_status | 217 | 208 |

| toi | 189 | 236 |

| sub\_toi | 142 | 283 |

| submission\_date | 209 | 216 |

| requested\_effective\_date | 139 | 286 |

| disposition\_date | 160 | 265 |

| state\_tracking\_number | 125 | 300 |



Total populated entity values: 2,753.



\## 5. Dataset Composition

\- Batch 001: 50 records

\- Batch 002: 75 records

\- Batch 003: 75 records

\- Batch 004: 75 records

\- Batch 005: 75 records

\- Batch 006: 75 records

\- Combined total: 425 records

\- Separate pilot dataset: 20 records, not included in this combined file.



\## 6. Data Integrity

\- Original batch files were preserved.

\- Combined dataset was created as a separate processed file.

\- UTF-8 BOM encoding issue was identified and corrected.

\- Combined dataset was recreated using UTF-8 without BOM.

\- Record count, unique IDs, and sequential ID range were verified.



\## 7. Limitations

\- All 425 records are synthetic practice examples, not authentic insurance filings.

\- Automated checks do not establish complete semantic correctness.

\- The schema and annotation guidelines are provisional.

\- Organization-specific schema and authentic ground-truth evaluation requirements must be confirmed separately.



\## 8. Final Result

The six synthetic batches were successfully combined into one dataset containing 425 records.



Structural validation passed with zero errors and zero duplicate IDs. Annotation quality checks reported zero errors. All 58 warnings had already been manually verified during individual batch reviews.



The combined dataset is retained as synthetic practice data and is not designated as authentic ground truth.

