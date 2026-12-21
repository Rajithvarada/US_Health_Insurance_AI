# Day 2 â€” Final Audit Closure Checkpoint



**Project:** US Health Insurance Entity Extraction  

**Date:** 2026-12-15  

**Checkpoint:** Day 2 audit and reconciliation  

**Status:** Day 2 audit and documentation completed; downstream work tracked separately.



## 1. Objective



Reconcile the OLD-schema, NEW-schema, and B013 quarantine datasets, verify reviewed-copy corrections, validate structural integrity, and document unresolved annotation and schema decisions.



## 2. Dataset Inventory



| Dataset | Records |

|---|---:|

| OLD schema | 2,150 |

| NEW schema | 2,775 |

| B013 quarantine | 75 |

| **Total** | **5,000** |



All three dataset groups remain separately maintained. No unapproved OLD-to-NEW schema migration or B013 conversion was performed.



## 3. Structural Validation



The Day 2 schema validation report confirms:



- 5,000 records accounted for.

- 2,150 OLD-schema records validated.

- 2,775 NEW-schema records validated.

- 75 B013 quarantine records validated.

- Zero invalid JSON records.

- Zero missing IDs within the reviewed dataset copies.

- Zero duplicate IDs within the validated dataset.

- No schema-key or entity-value-type errors in the respective validated groups.



**Result: Structural validation passed.**



The previously identified 30-ID gap (ENT00896â€“ENT00925) remains unresolved. These IDs were not fabricated or recovered from unsupported sources.



## 4. Encoding Reconciliation



The encoding repair log contains 15 affected record IDs:



| Source | Affected records |

|---|---:|

| OLD schema | 12 |

| NEW schema | 3 |

| B013 | 0 |

| **Total** | **15** |



The four reviewed copies were scanned for known mojibake patterns:



- old\_schema\_records\_corrected.jsonl

- new\_schema\_records\_corrected.jsonl

- new\_schema\_records\_reviewed.jsonl

- b013\_quarantine\_corrected.jsonl



All four scans returned zero matching lines.



### B013 BOM verification



A byte-level comparison of the original and corrected B013 files established:



- Both files contain 75 records.

- Both files contain the same record IDs.

- Parsed JSON records are identical.

- Original file has no UTF-8 BOM.

- Corrected file has a UTF-8 BOM.

- The 3-byte file-size difference is explained by the BOM.



Therefore, the B013 change-summary entry labelled as one text change represents a file-level BOM difference, not a JSON record-text correction.



## 5. Reviewed-Copy Correction Reconciliation



The reviewed-copy change summary and record-level comparison establish:



| Comparison | Records changed | Text changes | Entity changes |

|---|---:|---:|---:|

| OLD encoding correction | 12 | 12 | 0 |

| NEW disposition correction | 4 | 3 | 1 |

| NEW TOI corrections | 44 | 0 | 44 |

| B013 BOM correction | 1 file-level event | 1 reported | 0 |

&#x20;

The NEW dataset lineage was independently compared:



- Corrected copy: 2,775 records.

- Reviewed copy: 2,775 records.

- TOI-reviewed copy: 2,775 records.

- No missing or additional IDs between these copies.

- One disposition-date entity correction was verified for ENT02286.

- Forty-four TOI-code entity corrections were verified.



**Total verified entity-value corrections: 45.**



Original raw files were preserved. Corrections remain in separate reviewed copies.



## 6. Manual Review and Annotation Quality



The annotation quality review is substantially completed, but not every field across all 5,000 records has been individually verified or certified.



Key outstanding record-level reviews:



- ENT03709 â€” source wording anomaly; preserve original wording pending resolution.

- ENT01751 â€” Personal versus Small Group classification conflict.

- ENT04348 â€” acknowledgment date versus filing date ambiguity.

- ENT00191 â€” source-supported Sub-TOI correction candidate.

- ENT00985 and ENT00992 â€” confirmed-proposed EFFECTIVE\_DATE corrections in the separate manual review log.

- Three OLD submission-date candidates require clarification.

- 296 OLD empty-status keyword candidates are not confirmed Pending annotations.

- 47 NEW populated product-type candidates require classification review.

- Empty fields without explicit source evidence remain empty.



The 44 NEW parent TOI corrections and ENT02286 disposition-date correction are verified in separate reviewed copies. The 12 NEW Sub-TOI records without explicit parent TOI remain unchanged.



No unsupported inference or automatic correction is permitted.



## 7. Internal Dataset and Annotation Decisions



The following project-level decisions are documented:



1\. Preserve OLD and NEW schemas separately; do not apply a guessed lossy mapping.

2\. Preserve original filing-status values. Maintain normalized status groupings separately.

3\. Do not infer SERFF or state tracking identifiers from generic tracking references.

4\. Do not infer jurisdiction or carrier without explicit source evidence.

5\. Preserve filing-type source values; any canonical grouping must retain original values and provenance.

6\. Do not infer product type from product names, TOI, or Sub-TOI alone.

7\. Do not derive parent TOI from Sub-TOI without explicit source evidence or a validated reference table.

8\. Keep B013 quarantined until its conversion and validation rules are established.

9\. Keep the 30 unrecovered IDs documented; do not fabricate or renumber records.



These are internal project decisions, not outstanding senior-approval requests.



## 8. Ground Truth, Dataset Split and Training Gate



- The 700â€“800-record evaluation subset is included within the existing 5,000 records, not additional data.

- The remaining 4,200â€“4,300 records are intended for training and validation.

- Ground-truth selection and individual verification are not yet complete.

- Dataset splitting must prevent source-group leakage and preserve traceability.

- Evaluation records must be verified and frozen before training.

- The existing 425-record Qwen pilot is not certified ground truth.



**Explicit senior approval gate before training:**

- Confirm the Qwen-specific training JSONL format.

- Send 3â€“4 representative Qwen-formatted records for senior review and confirmation.



No training readiness or senior approval is claimed until this gate is satisfied.



## 9. Final Day 2 Assessment



**Completed:**

- Dataset inventory and schema separation.

- Structural validation and encoding reconciliation.

- Reviewed-copy lineage and correction verification.

- Annotation quality audit documentation.

- Internal schema, extraction and normalization decisions.

- Missing-ID investigation within the documented search scope.

- Documentation of unresolved record-level issues.



**Remaining downstream work:**

- Resolve outstanding record-level annotation reviews.

- Complete ground-truth verification and selection.

- Execute leakage-safe dataset splitting.

- Prepare Qwen-formatted representative samples and obtain senior confirmation.



**Final checkpoint status:**



DAY 2 AUDIT AND DOCUMENTATION: COMPLETED.



ANNOTATION CERTIFICATION: NOT YET COMPLETE.



GROUND-TRUTH AND DATASET SPLIT: PENDING.



QWEN TRAINING APPROVAL: PENDING SENIOR CONFIRMATION.



This checkpoint does not claim that all 5,000 records are individually annotation-certified or ready for training.



**Evidence principle:** Original raw data remains preserved. Corrections and reviews remain in separate artifacts. No unresolved value has been silently inferred or promoted to an approved canonical annotation.


