\# Batch 003 – Dataset Review Report



\## 1. Batch Information

\- Batch ID: 003

\- Record range: ENT00146 – ENT00220

\- Total records: 75

\- Data type: Synthetic practice data

\- Generation method: Gemini-assisted generation

\- Entity schema: 13 predefined entity fields



\## 2. Structural Validation

\- Total records: 75

\- Unique IDs: 75

\- Duplicate IDs: 0

\- Validation errors: 0

\- Result: PASSED



\## 3. Automated Annotation Quality Check

\- Records checked: 75

\- Errors: 0

\- Warnings for manual review: 13

\- Result: AUTOMATED CHECKS PASSED



\## 4. Manual Review of Warnings

All 13 warnings were manually inspected.



\- 11 records used the source wording "Withdrew" or "withdrew", correctly mapped to `Withdrawn`.

\- 2 records used "received approval", correctly mapped to `Approved`.

\- All 13 status annotations were semantically correct.

\- No annotation corrections were required.



Result: MANUAL REVIEW PASSED (13/13).



\## 5. Entity Distribution



| Entity | Populated | Absent |

|---|---:|---:|

| jurisdiction | 36 | 39 |

| product | 40 | 35 |

| product\_type | 40 | 35 |

| company\_name | 66 | 9 |

| filing\_id | 60 | 15 |

| filing\_type | 46 | 29 |

| filing\_status | 41 | 34 |

| toi | 11 | 64 |

| sub\_toi | 10 | 65 |

| submission\_date | 36 | 39 |

| requested\_effective\_date | 23 | 52 |

| disposition\_date | 30 | 45 |

| state\_tracking\_number | 30 | 45 |



Total populated entity values: 469.



\## 6. Annotation Corrections Applied Before Validation

Five corrections were applied:

\- ENT00181: product\_type changed to empty.

\- ENT00193: product\_type changed to empty.

\- ENT00212: product\_type changed to empty.

\- ENT00151: sub\_toi changed to empty pending schema confirmation.

\- ENT00191: sub\_toi changed to empty pending schema confirmation.



The complete corrected dataset was regenerated and saved before validation.



\## 7. Coverage Observations

\- Company name and filing ID have relatively strong coverage.

\- Product and product\_type have moderate coverage.

\- TOI and sub-TOI have relatively low coverage and should receive attention in future batches.

\- Entity values were extracted only when supported by the source text.



\## 8. Limitations

\- Records are synthetic practice examples, not verified real-world filings.

\- Automated checks do not prove semantic correctness.

\- Manual review was performed against the provisional entity schema.

\- This batch is not certified ground truth.

\- HO-3 and HO-6 sub-TOI classifications were left empty pending schema confirmation.



\## 9. Final Status

\- Structural validation: PASSED

\- Automated annotation checks: PASSED

\- Manual warning review: PASSED

\- Dataset statistics: GENERATED

\- Total accepted records in Batch 003: 75



Batch 003 review completed successfully.

