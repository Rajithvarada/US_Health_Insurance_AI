# Day 2 — Schema Validation Report



**Project:** US Health Insurance Entity Extraction  

**Audit date:** 2026-12-15  

**Status:** Structural validation passed



## 1. Objective



Validate the separated OLD-schema, NEW-schema, and B013 quarantine datasets after encoding correction and reviewed-copy updates.



The validation checks JSON parsing, record counts, unique IDs, missing IDs, duplicate IDs, exact schema keys, and entity value types.



## 2. Dataset Validation Results



| Dataset | Records | Unique IDs | Invalid JSON | Missing IDs | Duplicate IDs |

|---|---:|---:|---:|---:|---:|

| OLD reviewed | 2,150 | 2,150 | 0 | 0 | 0 |

| NEW TOI reviewed | 2,775 | 2,775 | 0 | 0 | 0 |

| B013 quarantine | 75 | 75 | 0 | 0 | 0 |

| **Total** | **5,000** | **5,000** | **0** | **0** | **0** |



## 3. OLD Schema Validation



**File:** `old_schema_records_corrected.jsonl`



- Records: 2,150

- Unique IDs: 2,150

- Invalid JSON: 0

- Missing IDs: 0

- Duplicate IDs: 0

- Schema errors: 0

- Non-string entity values: 0



All records contain the expected OLD-schema keys:



`jurisdiction`, `product`, `product_type`, `company_name`, `filing_id`, `filing_type`, `filing_status`, `toi`, `sub_toi`, `submission_date`, `requested_effective_date`, `disposition_date`, `state_tracking_number`.



**Result:** Passed.



## 4. NEW Schema Validation



**File:** `new_schema_toi_reviewed.jsonl`



- Records: 2,775

- Unique IDs: 2,775

- Invalid JSON: 0

- Missing IDs: 0

- Duplicate IDs: 0

- Schema errors: 0

- Non-string entity values: 0



All records contain the expected NEW-schema keys:



`carrier`, `jurisdiction`, `product`, `product_type`, `filing_id`, `state_tracking_number`, `filing_type`, `filing_status`, `submission_date`, `requested_effective_date`, `disposition_date`, `toi_code`, `sub_toi_code`.



**Result:** Passed.



## 5. B013 Quarantine Validation



**File:** `b013_quarantine_corrected.jsonl`



- Records: 75

- Unique IDs: 75

- Invalid JSON: 0

- Missing IDs: 0

- Duplicate ID groups: 0

- Missing source text: 0

- Records with entities arrays: 75



B013 has a different annotation structure and remains quarantined. It was validated for JSON integrity, IDs, source text, and annotation-array presence rather than incorrectly applying the OLD or NEW schema validator.



**Result:** Structural quarantine validation passed. B013 remains quarantined pending an internally validated conversion specification. No senior approval dependency is assumed for this internal decision.



## 6. Reviewed Dataset Corrections



The validated reviewed copies include:



- Encoding corrections in separate corrected datasets.

- NEW-schema disposition date correction for ENT02286.

- 44 source-supported NEW-schema parent TOI code corrections.

- Original raw and intermediate files preserved separately.



These corrections remain isolated in reviewed copies. Their promotion into any canonical dataset must follow documented source-evidence and internal review rules; they are not dependent on blanket senior approval.



## 7. Schema Governance

The OLD and NEW schemas both contain 13 keys, but their field names and classification representations differ.

Documented internal decisions:
1. Preserve OLD and NEW schemas separately; do not use guessed or lossy field mappings.
2. Preserve original filing and tracking identifiers; do not infer identifier type from generic wording.
3. Preserve original filing-status values and maintain normalization separately.
4. Preserve original filing-type values and provenance when creating normalized groupings.
5. Do not infer product or product type without explicit source evidence or a documented classification rule.
6. Do not derive parent TOI from Sub-TOI without explicit source evidence or a validated reference table.
7. Keep B013 quarantined until its conversion and validation rules are established.

These are internal project decisions and are not blanket senior-approval dependencies.

The explicit senior approval gate before training is the Qwen-specific JSONL format and three to four representative formatted samples.

## 8. Conclusion

All 5,000 records across the three dataset partitions passed the applicable structural checks.

The OLD and NEW reviewed datasets passed exact schema and string-type validation. B013 passed its separate quarantine integrity checks and remains quarantined.

**Day 2 schema structural validation: PASSED.**

**Day 2 audit and documentation: COMPLETED.**

Semantic annotation certification, ground-truth verification, and dataset splitting remain downstream work. Senior confirmation of the Qwen-specific JSONL format and representative samples is required before training.

This report does not claim full annotation certification or training readiness.
