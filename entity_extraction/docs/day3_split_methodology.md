# DAY 3 - DATASET SPLIT METHODOLOGY



**Project:** US Health Insurance Entity Extraction  

**Canonical source:** `entity_dataset_combined_raw_5000.jsonl`  

**Total canonical records:** 5,000



## 1. OBJECTIVE



Define a reproducible, schema-aware and leakage-conscious dataset split for training, validation and gold evaluation.



The split must preserve source traceability, schema identity, category representation and evaluation-set independence.



The canonical raw dataset must remain unchanged.



## 2. DATASET SCOPE



| Dataset group | Records | Handling |

|---|---:|---|

| OLD schema | 2,150 | Eligible for split |

| NEW schema | 2,775 | Eligible for split |

| SPAN_LIST | 75 | Separate quarantine |

| **Total** | **5,000** | |



The 4,925 dictionary records are eligible for the proposed train/validation/evaluation allocation.



The 75 SPAN_LIST records are excluded from this allocation until a separately validated conversion specification is established.



OLD and NEW schemas must remain identifiable and follow their respective annotation rules. No automatic schema mapping or merging is permitted.



## 3. PROPOSED ALLOCATION



The proposed allocation for the 4,925 dictionary records is:



| Split | Target records | Approximate percentage |

|---|---:|---:|

| Training | 3,340 | 67.8% |

| Validation | 835 | 17.0% |

| Gold evaluation | 750 | 15.2% |

| **Total** | **4,925** | **100%** |



The 750 gold evaluation records are included within the original 5,000 records, not additional records.



The 75 SPAN_LIST records remain outside these split totals.



## 4. PROPOSED SCHEMA-WISE ALLOCATION



| Schema | Training | Validation | Gold evaluation | Total |

|---|---:|---:|---:|---:|

| OLD | 1,458 | 365 | 327 | 2,150 |

| NEW | 1,882 | 470 | 423 | 2,775 |

| **Total** | **3,340** | **835** | **750** | **4,925** |



These are proportional planning targets, not final assignments.



Actual counts may change slightly to respect grouping constraints, rare-category representation and leakage prevention. Any deviation must be documented.



## 5. STRATIFICATION REQUIREMENTS



Consider the following attributes during allocation:



1\. Schema group: OLD and NEW.

2\. Product type: Personal, Commercial and Empty.

3\. Original filing-type values and schema + filing-type combinations.

4\. Rare filing-type/product-type combinations.

5\. Canonical batch membership.

6\. Relevant entity coverage differences.



Do not force identical distributions when the source data does not support them.



Do not infer missing product_type values or other entities from batch patterns.



Preserve original annotation values and source provenance.



The 78 rare filing-type/product-type combinations identified in the rare-combination audit must be considered during evaluation selection.



The 66 combinations found in 1â€“3 batches are a separate batch-frequency measure and must not be confused with the 78 record-frequency combinations.



## 6. LEAKAGE-AWARE GROUPING



The Day 5 audits identified:



\- 18 original near-duplicate candidates, manually reviewed.

\- 48 expanded template-similarity candidates, manually reviewed.

\- Zero confirmed duplicate filing pairs in the reviewed candidates.

\- 44 candidate pairs within the same canonical batch.

\- 4 candidate pairs crossing canonical batch boundaries.



The 48 candidate relationships are heuristic similarity findings, not confirmed duplicate filings.



**Allocation rules:**



1\. Preserve the candidate-pair relationship information.

2\. Where feasible, assign both records in a candidate pair to the same split.

3\. Where candidate relationships overlap, consider connected candidate groups as allocation units.

4\. Review any candidate group that would otherwise cross training, validation or evaluation boundaries.

5\. Do not delete records solely because their narratives are similar.

6\. Do not rely on batch membership alone to prevent leakage.

7\. Document any unavoidable cross-split candidate relationship and its review outcome.



The expanded similarity scan is not exhaustive. Its shingle-frequency filtering may have missed other similar records. Passing this audit does not prove zero leakage.



No verified source_group field or reliable source-group mapping has been established. The inspected group backup files are annotation/correction snapshots, not independent source groups.



## 7. GOLD EVALUATION SET REQUIREMENTS



The proposed gold evaluation set contains 750 records.



Selection requirements:



\- Select records from the canonical dictionary dataset.

\- Preserve OLD and NEW schema representation.

\- Consider product-type and filing-type coverage.

\- Include rare categories where feasible.

\- Review candidate similarity relationships.

\- Manually verify entity annotations against source narratives.

\- Record reviewer decisions and unresolved issues.

\- Preserve original record IDs and source text.

\- Exclude all gold evaluation records from training and training-data preparation.

\- Freeze the gold evaluation set after manual verification.



The existing 425-record Qwen SFT pilot is an experimental artifact, not a gold evaluation set or independent approval record.



## 8. REPRODUCIBILITY AND TRACEABILITY



The eventual split process must record:



\- Random seed.

\- Split methodology and allocation rules.

\- Original record ID.

\- Original schema group.

\- Canonical source batch.

\- Assigned split.

\- Relevant candidate-pair/group identifiers.

\- Any manual override and its reason.



The same source record must not appear in more than one split.



The canonical raw dataset must not be edited to implement split assignments.



Generate separate split artifacts and a manifest containing the assigned record IDs.



## 9. REQUIRED VALIDATION BEFORE FREEZING



After split assignment, verify:



1\. Total dictionary records across all splits equal 4,925.

2\. Training, validation and gold evaluation contain no overlapping IDs.

3\. Every assigned ID exists in the canonical raw dataset.

4\. No SPAN_LIST record has entered the dictionary splits.

5\. OLD and NEW schema identities are preserved.

6\. Product-type distributions are reported separately by schema and split.

7\. Filing-type and rare-category representation is reported.

8\. Candidate-pair relationships across split boundaries are reviewed.

9\. Gold evaluation annotations have been manually verified.

10\. All deviations from target counts are documented.

11\. Source ID traceability is complete.



Do not declare the split leakage-free solely because automated checks pass.



## 10. APPROVAL AND PROJECT GATES



Internal split-design decisions must be resolved using source evidence, documented rules and audit findings.



The explicit senior review gate before model training remains:



\- Review the model-specific Qwen JSONL format.

\- Review 3â€“4 representative formatted samples.

\- Obtain confirmation of the proposed Qwen training format before training.



This senior review gate does not replace internal dataset validation or gold-set verification.



## 11. CURRENT STATUS



| Activity | Status |

|---|---|

| Canonical dataset integrity audit | Completed |

| Schema and entity coverage audit | Completed |

| Product-type distribution audit | Completed |

| Filing-type distribution audit | Completed |

| Rare-combination audit | Completed |

| Duplicate and template similarity audit | Completed |

| Proposed allocation targets | Defined |

| Split methodology documentation | Prepared |

| Actual record assignment | Not started |

| Gold evaluation selection | Not started |

| Split validation | Not started |

| Gold evaluation freeze | Not started |

| Qwen format senior review | Pending |

| Model training | Not started |



**Important:** This document defines the proposed methodology. It does not claim that the final split has been created, approved or verified.



**Raw dataset status:** Unchanged.


