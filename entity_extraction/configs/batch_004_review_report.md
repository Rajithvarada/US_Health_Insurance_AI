\# Batch 004 – Dataset Review Report



\## 1. Batch Information

\- Batch: 004

\- Record IDs: ENT00221–ENT00295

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

\- Warnings: 13

\- Result: Automated checks passed.



\### Warning Review

All 13 warnings were manually verified.

\- "withdrew" correctly maps to "Withdrawn".

\- "received approval" correctly maps to "Approved".

\- These were wording-related checker warnings.

\- No additional data corrections were required.



\## 4. Dataset Statistics



| Entity | Populated | Absent |

|---|---:|---:|

| jurisdiction | 53 | 22 |

| product | 30 | 45 |

| product\_type | 5 | 70 |

| company\_name | 66 | 9 |

| filing\_id | 57 | 18 |

| filing\_type | 26 | 49 |

| filing\_status | 36 | 39 |

| toi | 43 | 32 |

| sub\_toi | 42 | 33 |

| submission\_date | 24 | 51 |

| requested\_effective\_date | 15 | 60 |

| disposition\_date | 28 | 47 |

| state\_tracking\_number | 25 | 50 |



Total populated entity values: 450.



\## 5. Annotation Review Notes

\- ENT00277 product\_type was corrected to an empty string because "homeowners policy" is not an allowed explicit Personal/Commercial category under the provisional schema.

\- Product type is populated only when explicitly supported by the input text.

\- Jurisdiction is not inferred from tracking-number prefixes.

\- Dates associated only with a Pending status are not automatically treated as submission or disposition dates.

\- HO-3, HO-5, DP-1 and DP-3 sub-TOI code mappings require confirmation against the final approved schema.



\## 6. Final Status

\- Structural validation: PASSED

\- Automated annotation checks: PASSED

\- Manual warning review: COMPLETED

\- Additional corrections required: NONE IDENTIFIED



Note: These are synthetic practice examples, not verified real-world filings or confirmed ground-truth annotations. The entity schema remains provisional pending confirmation of the actual required schema.

