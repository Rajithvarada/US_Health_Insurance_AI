# Day 2 — Reviewed Copy Correction Summary



**Project:** US Health Insurance Entity Extraction  

**Date:** 2026-12-15  

**Status:** Corrections compared and verified; senior approval pending.



## 1. Objective



Document the differences between original audit datasets and their reviewed copies. Original source files were preserved. All corrections were applied to separate reviewed copies.



## 2. Comparison Results



| Comparison | Original records | Reviewed records | Records changed | Text changes | Entity value changes |

|---|---:|---:|---:|---:|---:|

| OLD encoding correction | 2,150 | 2,150 | 12 | 12 | 0 |

| NEW disposition correction | 2,775 | 2,775 | 4 | 3 | 1 |

| NEW TOI corrections | 2,775 | 2,775 | 44 | 0 | 44 |

| B013 encoding correction | 75 | 75 | 1 | 1 | 0 |



All comparisons reported zero missing IDs and zero new IDs.



## 3. Verified Entity Corrections



### 3.1 NEW disposition date



- Record: `ENT02286`

- Field: `disposition_date`

- Original value: empty

- Reviewed value: `2026-04-02`

- Evidence: Source text explicitly states approval as of this date.

- Status: Corrected in reviewed copy; senior approval pending.



### 3.2 NEW TOI parent-code corrections



A total of 44 records had an empty `toi_code` while their source text explicitly supported a parent TOI code. These values were populated in `new_schema_toi_reviewed.jsonl`.



Verified record IDs:



`ENT04462`, `ENT04479`, `ENT04490`, `ENT04501`, `ENT04517`, `ENT04543`, `ENT04556`, `ENT04564`, `ENT04571`, `ENT04576`, `ENT04581`, `ENT04586`, `ENT04599`, `ENT04682`, `ENT04689`, `ENT04714`, `ENT04725`, `ENT04730`, `ENT04741`, `ENT04746`, `ENT04763`, `ENT04783`, `ENT04795`, `ENT04805`, `ENT04838`, `ENT04978`, `ENT04982`, `ENT04986`, `ENT04990`, `ENT04994`, `ENT04998`, `ENT05002`, `ENT05006`, `ENT05010`, `ENT05014`, `ENT05018`, `ENT05022`, `ENT05026`, `ENT05030`, `ENT05034`, `ENT05038`, `ENT05042`, `ENT05046`, `ENT05050`.



Twelve records were deliberately left without a parent TOI because the source text did not explicitly identify one:



`ENT04704`, `ENT04905`, `ENT04913`, `ENT04919`, `ENT04928`, `ENT04932`, `ENT04941`, `ENT04948`, `ENT04953`, `ENT04957`, `ENT04964`, `ENT04972`.



No parent TOI was inferred from a Sub-TOI code alone.



## 4. Encoding-Only Corrections



- OLD dataset: 12 text encoding corrections.

- NEW disposition reviewed copy: 3 text encoding corrections.

- B013 quarantine: 1 text encoding correction.



These changes corrected text encoding only; they did not alter entity values.



## 5. Structural Comparison Results



All four comparisons retained their original record counts and IDs:



- OLD: 2,150 records.

- NEW: 2,775 records.

- B013 quarantine: 75 records.

- No missing IDs.

- No new IDs.



The NEW TOI reviewed copy was separately validated with 2,775 records, 2,775 unique IDs, zero structural errors, and zero TOI/Sub-TOI prefix mismatches.



## 6. Change Summary



Across the four comparison operations, 61 record-change events were reported. These include text-only encoding changes and entity corrections; they should not be interpreted as 61 distinct annotation corrections.



The verified entity-value corrections comprise 45 changes:

- 1 disposition date correction.

- 44 parent TOI code corrections.



## 7. Approval and Data Governance



- Original JSONL files remain unchanged.

- Corrected records remain in separate reviewed copies.

- No unsupported values were automatically inferred.

- Twelve unresolved parent TOI cases remain empty.

- Senior approval is still required before treating reviewed copies as approved training data.



**Conclusion:** The reviewed-copy comparison and targeted entity correction verification are complete. The correction summary records the exact scope of changes while preserving the original datasets for traceability.

