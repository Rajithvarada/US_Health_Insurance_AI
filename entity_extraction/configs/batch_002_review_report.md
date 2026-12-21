

\# Batch 002 – Dataset Review Report



\## 1. Batch Information



\- Batch ID: 002

\- Record count: 75

\- First record ID: ENT00071

\- Last record ID: ENT00145

\- Data format: JSONL

\- Data type: Synthetic practice data

\- Entity schema: 13 predefined fields



\## 2. Structural Validation



\- Total records: 75

\- Unique IDs: 75

\- Duplicate IDs: 0

\- Structural validation errors: 0

\- Result: PASSED



\## 3. Automated Annotation Quality Check



\- Records checked: 75

\- Errors: 0

\- Warnings for manual review: 0

\- Result: AUTOMATED CHECKS PASSED



Note: Automated checks verify structural and basic annotation consistency. They do not guarantee semantic correctness.



\## 4. Entity Distribution



| Entity | Populated | Absent |

|---|---:|---:|

| jurisdiction | 69 | 6 |

| product | 20 | 55 |

| product\_type | 22 | 53 |

| company\_name | 70 | 5 |

| filing\_id | 66 | 9 |

| filing\_type | 41 | 34 |

| filing\_status | 35 | 40 |

| toi | 37 | 38 |

| sub\_toi | 19 | 56 |

| submission\_date | 31 | 44 |

| requested\_effective\_date | 22 | 53 |

| disposition\_date | 25 | 50 |

| state\_tracking\_number | 21 | 54 |



Total populated entity values: 478



\## 5. Manual Review Observations



\- Reviewed records against the provisional 13-field schema.

\- Checked whether extracted values were explicitly supported by input text.

\- Checked product\_type values for explicit association with the insurance product.

\- Checked filing dates and avoided treating Pending status dates as disposition dates.

\- Checked examples where no target entities were present.

\- No definite semantic corrections were identified during the initial review.



\## 6. Coverage Observations



\- Jurisdiction, company\_name, and filing\_id have relatively high coverage.

\- Product and product\_type have moderate coverage.

\- Sub-TOI, requested effective date, and state tracking number have lower coverage.

\- Low coverage does not automatically indicate a data quality problem. Missing entities must remain empty when the source text does not contain them.



\## 7. Limitations



\- These are synthetic practice records, not verified real-world insurance filing records.

\- Manual review was performed against the provisional schema, not a confirmed confidential company schema.

\- Automated validation cannot establish complete semantic correctness.

\- This batch must not be represented as an expert-certified ground-truth dataset.



\## 8. Final Status



Batch 002 completed structural validation, automated annotation checks, entity distribution analysis, and initial manual semantic review.



Status: REVIEWED – PROVISIONAL PRACTICE DATA



