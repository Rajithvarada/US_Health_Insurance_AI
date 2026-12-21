\# Day 3 – Entity Schema Audit Report



\## 1. Objective



Inspect the existing Entity Extraction dataset schemas, configuration files, annotation guidelines, and entity distribution to identify schema inconsistencies before dataset consolidation and model training.



The audit covers:

\- OLD schema records

\- NEW schema records

\- B013 quarantined records

\- Existing schema configuration files

\- Annotation guidelines and coverage plan

\- Entity population statistics

\- Unresolved annotation and normalization questions



\## 2. Dataset Inventory



| Dataset | Records | Percentage |

|---|---:|---:|

| OLD schema | 2,150 | 43.0% |

| NEW schema | 2,775 | 55.5% |

| B013 quarantine | 75 | 1.5% |

| Total | 5,000 | 100% |



The original raw batch files were preserved. Separate audit copies were created for OLD, NEW, and B013 records.



\## 3. Schema Comparison



\### OLD schema – 13 fields



1\. jurisdiction

2\. product

3\. product\_type

4\. company\_name

5\. filing\_id

6\. filing\_type

7\. filing\_status

8\. toi

9\. sub\_toi

10\. submission\_date

11\. requested\_effective\_date

12\. disposition\_date

13\. state\_tracking\_number



\### NEW schema – 13 fields



1\. carrier

2\. jurisdiction

3\. product

4\. product\_type

5\. filing\_id

6\. state\_tracking\_number

7\. filing\_type

8\. filing\_status

9\. submission\_date

10\. requested\_effective\_date

11\. disposition\_date

12\. toi\_code

13\. sub\_toi\_code



\### Apparent field correspondence



| OLD field | NEW field | Audit observation |

|---|---|---|

| company\_name | carrier | Possible rename; semantics require confirmation |

| toi | toi\_code | Possible rename; code representation requires confirmation |

| sub\_toi | sub\_toi\_code | Possible rename; code representation requires confirmation |

| Other 10 fields | Same names | Names match; definitions and annotation behavior still require review |



Both schemas contain 13 fields, but they are not identical. No automatic mapping or conversion has been approved.



\## 4. Configuration File Findings



The following files were inspected:



\- `entity\_extraction/configs/entity\_schema.json`

\- `entity\_extraction/configs/entity\_extraction\_system\_prompt.txt`

\- `entity\_extraction/configs/annotation\_guidelines.md`

\- `entity\_extraction/configs/entity\_coverage\_plan.md`



All four configuration documents currently describe the OLD schema.



The configuration files use:

\- `company\_name`

\- `toi`

\- `sub\_toi`



The NEW dataset uses:

\- `carrier`

\- `toi\_code`

\- `sub\_toi\_code`



This establishes a documentation-to-dataset inconsistency that must be resolved before final dataset preparation and training.



\## 5. Entity Distribution – OLD Schema



Dataset: `old\_schema\_records.jsonl`



Total records: 2,150



| Entity | Populated | Absent | Coverage |

|---|---:|---:|---:|

| jurisdiction | 1,905 | 245 | 88.6% |

| product | 1,706 | 444 | 79.3% |

| product\_type | 1,391 | 759 | 64.7% |

| company\_name | 1,926 | 224 | 89.6% |

| filing\_id | 1,586 | 564 | 73.8% |

| filing\_type | 1,579 | 571 | 73.4% |

| filing\_status | 1,434 | 716 | 66.7% |

| toi | 1,162 | 988 | 54.0% |

| sub\_toi | 885 | 1,265 | 41.2% |

| submission\_date | 1,429 | 721 | 66.5% |

| requested\_effective\_date | 1,033 | 1,117 | 48.0% |

| disposition\_date | 960 | 1,190 | 44.7% |

| state\_tracking\_number | 818 | 1,332 | 38.0% |



Total populated entity values: 17,814.



\## 6. Entity Distribution – NEW Schema



Dataset: `new\_schema\_records.jsonl`



Total records: 2,775



| Entity | Populated | Absent | Coverage |

|---|---:|---:|---:|

| carrier | 2,689 | 86 | 96.9% |

| jurisdiction | 2,721 | 54 | 98.1% |

| product | 2,599 | 176 | 93.7% |

| product\_type | 1,895 | 880 | 68.3% |

| filing\_id | 2,541 | 234 | 91.6% |

| state\_tracking\_number | 1,974 | 801 | 71.1% |

| filing\_type | 2,491 | 284 | 89.8% |

| filing\_status | 2,597 | 178 | 93.6% |

| submission\_date | 2,473 | 302 | 89.1% |

| requested\_effective\_date | 2,312 | 463 | 83.3% |

| disposition\_date | 1,293 | 1,482 | 46.6% |

| toi\_code | 2,192 | 583 | 79.0% |

| sub\_toi\_code | 1,834 | 941 | 66.1% |



Total populated entity values: 29,611.



\## 7. Distribution Analysis



The NEW schema dataset has higher populated coverage than the OLD schema dataset for the apparent corresponding fields.



Notable observations:



\- OLD `company\_name`: 89.6%; NEW `carrier`: 96.9%.

\- OLD `toi`: 54.0%; NEW `toi\_code`: 79.0%.

\- OLD `sub\_toi`: 41.2%; NEW `sub\_toi\_code`: 66.1%.

\- `product\_type` coverage is 64.7% in OLD and 68.3% in NEW.

\- `disposition\_date` coverage is 44.7% in OLD and 46.6% in NEW.

\- `state\_tracking\_number` coverage is 38.0% in OLD and 71.1% in NEW.



These figures describe populated values only. They do not establish annotation accuracy or prove that one schema is better.



An empty value may be correct when the information is not explicitly present in the source text.



\## 8. Sample-Level Annotation Observations



\### OLD sample



The OLD sample contains a SERFF tracking ID in the source text, but the value is assigned to `filing\_id`, while `state\_tracking\_number` is empty.



This raises a classification question because the schema describes `state\_tracking\_number` as a number assigned by the state.



\### NEW sample



The NEW sample contains a filing ID and a separate state tracking number.



It also contains:

\- Source wording: "currently under review"

\- Extracted status: `Pending`

\- Source wording: "Rate and Form"

\- Extracted filing type: `Rate, Form`

\- Dates represented in ISO `YYYY-MM-DD` format.



These may be intentional normalization rules, but the approval and exact definitions need confirmation.



\## 9. Validation and Data Integrity Findings



The audit-only OLD and NEW files were checked for structural integrity.



| Check | OLD | NEW |

|---|---:|---:|

| Records | 2,150 | 2,775 |

| Wrong schema keys | 0 | 0 |

| Non-string entity values | 0 | 0 |

| Invalid JSON records | 0 | 0 |



The updated validation scripts support both schema versions.



Representative checks also passed for OLD, NEW, B001, and the pilot dataset. B013 is intentionally incompatible with the standard entities-object validation and remains quarantined.



Structural validation does not replace manual semantic verification.



\## 10. B013 Quarantine



B013 contains 75 records:

\- 58 Commercial Lines records

\- 17 Personal Lines records



Its structure differs from the standard OLD and NEW entity-object formats.



Decision: keep B013 quarantined until its intended schema and treatment are confirmed. Do not force-convert these records into either standard schema.



\## 11. Outstanding Decisions



The following questions require confirmation before consolidation and training:



1\. Should the canonical field be `company\_name` or `carrier`?

2\. Should the canonical fields be `toi` and `sub\_toi`, or `toi\_code` and `sub\_toi\_code`?

3\. Are the apparent field correspondences semantically equivalent?

4\. Is `Under Review` officially normalized to `Pending`?

5\. Is `Rate and Form` officially normalized to `Rate, Form`?

6\. What is the exact distinction between `filing\_id` and `state\_tracking\_number`?

7\. How should B013 be handled: separate dataset, separate task, or excluded?

8\. Should OLD and NEW datasets remain separate until canonical schema approval?



\## 12. Recommendations



Until these decisions are confirmed:



\- Preserve all original raw files.

\- Keep OLD and NEW audit datasets separate.

\- Keep B013 quarantined.

\- Do not automatically rename or map fields.

\- Do not overwrite existing processed or Qwen SFT datasets.

\- Do not begin final consolidation or model training.

\- Maintain the distinction between structural validation and semantic review.

\- Obtain confirmation of the canonical schema and normalization rules before proceeding.



\## 13. Day 3 Conclusion



The audit identified two standard 13-field schema versions across 4,925 records, plus 75 quarantined B013 records.



The OLD configuration documents do not match the NEW dataset field names. Entity population coverage differs between the two datasets, and sample-level observations raise questions about status normalization, filing type normalization, and filing identifier classification.



The missing ID range ENT00896–ENT00925 also remains unresolved, as documented in the separate Day 3 Missing ID Investigation Report.



No original dataset files were modified as part of this audit.



\*\*Day 3 schema audit completed. Canonical schema approval and unresolved annotation decisions remain pending.\*\*

