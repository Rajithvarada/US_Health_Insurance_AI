# Day 5 — Duplicate and Leakage Audit Report

## 1. Objective

The objective of Day 5 was to investigate pilot dataset provenance, verify ID separation, identify exact duplicate text, detect potential near-duplicate records, and assess possible template reuse across the canonical 5,000-record dataset.

All investigations were read-only. Original raw datasets were not modified.

## 2. Pilot Provenance Verification

Files and scripts inspected:

- `entity_extraction/data/raw/entity_extraction_pilot.jsonl`
- `entity_extraction/src/create_pilot_dataset.py`
- `entity_extraction/src/correct_pilot_inputs.py`
- `entity_extraction/src/review_annotations.py`
- `entity_extraction/configs/combined_dataset_review_report.md`

Findings:

- Pilot dataset contains 20 records.
- Pilot IDs range from ENT0001 to ENT0020.
- Pilot records use the OLD 13-field schema.
- The creation script contains 20 hard-coded synthetic examples.
- The correction script contains two predefined text corrections.
- The review script displays annotations but does not record reviewer decisions or approval.
- The combined dataset review report explicitly excludes the pilot from the 425-record combined dataset.
- No independent pilot approval evidence was identified during this investigation.

**Conclusion:** Pilot creation provenance is partially established, but formal manual-review approval remains unverified. The pilot should remain separate unless its inclusion is supported by documented review.

## 3. Pilot and Primary Dataset ID Separation

Canonical primary files were selected using the exact filename pattern:

`entity_batch_001.jsonl` through `entity_batch_067.jsonl`

Results:

| Metric | Result |
|---|---:|
| Canonical batch files | 67 |
| Primary records | 5,000 |
| Unique primary IDs | 5,000 |
| Duplicate primary IDs | 0 |
| Pilot records | 20 |
| Unique pilot IDs | 20 |
| Pilot-primary ID overlap | 0 |

The primary dataset starts at ENT00021, while pilot IDs end at ENT00020.

Backup and converted files were excluded from the canonical inventory to avoid counting additional copies as primary records.

**Conclusion:** Pilot IDs do not overlap with canonical primary dataset IDs.

## 4. Exact Duplicate Text Audit

The canonical 5,000 records were grouped using trimmed exact input-text equality.

Results:

| Metric | Result |
|---|---:|
| Canonical records checked | 5,000 |
| Exact duplicate text groups | 0 |
| Records involved in exact duplicate groups | 0 |

**Conclusion:** No exact duplicate input-text groups were identified.

This check detects exact text matches only. It does not detect semantically equivalent or paraphrased records.

## 5. Near-Duplicate Candidate Audit — Original Method

A Python audit script was created:

`entity_extraction/src/audit_near_duplicates.py`

Output:

`entity_extraction/data/audit/near_duplicate_candidates.csv`

Methodology:

1. Read only canonical files matching `entity_batch_###.jsonl`.
2. Normalize input text by lowercasing and replacing dates, identifiers and numeric values with placeholders.
3. Group records by their first five normalized words.
4. Compare candidate pairs using Python `difflib.SequenceMatcher`.
5. Retain pairs with similarity scores of at least 0.85.
6. Export candidate pairs and their similarity scores to CSV.

Results:

| Metric | Result |
|---|---:|
| Canonical records | 5,000 |
| Similarity threshold | 0.85 |
| Candidate pairs | 18 |
| Candidate pairs manually inspected | 18 |
| Confirmed duplicate filing pairs | 0 |

### Important methodology limitation

The script compares records only when their first five normalized words match. Therefore, it can miss near duplicates with different opening phrases.

The 18 pairs represent heuristic candidates, not an exhaustive near-duplicate count. Character-level similarity also does not establish semantic duplication.

## 6. Expanded Template Similarity Audit

To investigate similarities beyond the first-five-word grouping limitation, a second audit script was developed:

`entity_extraction/src/audit_template_similarity.py`

Output:

`entity_extraction/data/audit/template_similarity_candidates.csv`

### Methodology

1. Read the canonical 5,000 records.
2. Normalize text and construct character-level 5-gram shingles.
3. Build a candidate-pair index using relatively rare shingles.
4. Limit shingle frequency to 5 to reduce overly common matches.
5. Generate candidate pairs from shared rare shingles.
6. Apply a SequenceMatcher quick-ratio pre-check and similarity comparison.
7. Apply the configured sequence similarity threshold of 0.78 and token Jaccard threshold of 0.65.
8. Export candidate pairs and their source texts for manual inspection.

### Automated results

| Metric | Result |
|---|---:|
| Canonical records | 5,000 |
| Candidate pairs generated | 21,633 |
| Candidate pairs reported | 48 |
| Maximum candidate limit | 100,000 |
| Rare-shingle frequency limit | 5 |
| Sequence similarity threshold | 0.78 |
| Token Jaccard threshold | 0.65 |

### Manual review results

All 48 reported candidate pairs were manually inspected using their supplied source texts.

| Metric | Result |
|---|---:|
| Candidate pairs reported | 48 |
| Candidate pairs manually inspected | 48 |
| Confirmed duplicate filing pairs | 0 |
| Distinct filing examples with similar templates | 48 |
| Unresolved pairs based on supplied text | 0 |

The inspected pairs generally differed in one or more meaningful filing attributes, including:

- Carrier or insurer.
- Product or plan.
- Jurisdiction.
- Filing identifier.
- State tracking number.
- Filing type.
- Submission date.
- Requested effective date.
- Filing status or disposition details.

Some pairs shared the same carrier, product, or jurisdiction. Those similarities alone did not establish that they represented the same filing.

**Conclusion:** No inspected pair was confirmed as a duplicate filing. The observed similarities are consistent with repeated synthetic narrative templates representing distinct filing examples.

### Important methodology limitations

This expanded audit is also heuristic, not exhaustive.

- Candidate generation excludes shingles appearing more than five times.
- Similar records without qualifying shared rare shingles may not enter the candidate set.
- The 48 reported pairs are the pairs that passed the configured candidate-generation and similarity thresholds.
- Similarity scores indicate textual resemblance, not filing identity or semantic equivalence.
- Manual conclusions are based on the supplied narrative text and should not be interpreted as independent verification against external regulatory source documents.

Therefore, the result must not be described as proof of zero template leakage.

## 7. Batch Relationship Analysis of Expanded Candidates

The 48 candidate pairs were mapped to their canonical source batch files using their record IDs and the canonical batch inventory.

Results:

| Relationship | Pair count |
|---|---:|
| Same batch | 44 |
| Cross batch | 4 |
| Unmapped IDs | 0 |
| Total pairs | 48 |

### Findings

- 44 of the 48 candidate pairs belong to the same canonical batch.
- 4 pairs cross canonical batch boundaries.
- All 48 pairs were successfully mapped.
- Similar narrative patterns occur both within and across batch boundaries.

This indicates that batch boundaries alone cannot guarantee separation of similar narrative templates.

The concentration of candidates within batches is useful evidence for designing a leakage-aware split. However, batch membership is not independently proven to be a complete source-group or template-family identifier.

**Conclusion:** Batch-aware splitting should be considered, but batch membership must not automatically be treated as definitive source provenance.

## 8. Annotation Review Observations

The following observations require review against the documented annotation guidelines and source evidence:

| Record(s) | Observation |
|---|---|
| ENT00751, ENT00801 | Source text says Submitted; annotation says Pending. |
| ENT02132, ENT02192 | Source text says Under Review; annotation says Pending. |
| ENT02133, ENT02193 | Source text says Disapproved; annotation says Rejected. |
| ENT02133 | Filing ID and state tracking number are absent from the text and annotation. |
| ENT02193 | Filing ID is present, but state tracking number is absent. |
| ENT02135 | Source text includes a final-action date, but disposition_date is empty. |
| ENT02546 | Source status is Pending Review. |
| ENT02564 | Source status is Under Review. |
| ENT03104 | Source status is Acknowledged. |
| ENT03124 | Source status is Accepted. |

These are review flags, not automatically confirmed annotation errors.

Original source values and provenance should be preserved. Any normalized status grouping or other derived classification must remain separate from the original annotation. Missing values must not be inferred without source support.

## 9. Data Integrity and Preservation

- No canonical raw batch file was modified.
- No records were deleted.
- No IDs were renamed or reassigned.
- No OLD-to-NEW schema conversion was performed.
- B013 was not merged into either standard schema.
- Backup and converted files were excluded from the canonical record count.
- The original near-duplicate candidate CSV was retained.
- The expanded template similarity candidate CSV was generated as a separate audit output.
- Batch mapping was performed as a read-only analysis.
- No model training was performed as part of this audit.

## 10. Day 5 Final Assessment

| Audit area | Result |
|---|---|
| Pilot provenance investigation | Completed; approval evidence unverified |
| Pilot-primary ID overlap | Zero overlap |
| Canonical primary ID uniqueness | 5,000 unique IDs |
| Exact duplicate text | Zero groups |
| Original near-duplicate candidate scan | 18 pairs |
| Original manual candidate inspection | 18 pairs inspected |
| Expanded template similarity scan | 48 pairs reported |
| Expanded manual candidate inspection | 48 pairs inspected |
| Confirmed duplicate filings among inspected pairs | Zero |
| Same-batch candidate relationships | 44 |
| Cross-batch candidate relationships | 4 |
| Unmapped candidate IDs | Zero |
| Annotation review flags | Identified |
| Original raw data preservation | Maintained |

### Overall conclusion

The Day 5 investigation found no confirmed duplicate filing pairs among the 18 original heuristic near-duplicate candidates or the 48 expanded template similarity candidates.

The exact duplicate text check found zero duplicate groups.

The dataset contains repeated synthetic sentence templates, including similarities within and across canonical batches. The inspected examples generally contain distinct filing identifiers, jurisdictions, dates, products, or filing attributes.

The expanded similarity audit improves coverage beyond the original first-five-word grouping method, but remains heuristic and cannot establish zero template leakage.

The pilot dataset remains separate because independent formal review approval was not established.

No dataset consolidation, schema conversion, record deletion, or model training was performed as part of this audit.

## 11. Downstream Decisions and Readiness

The following items are tracked separately from the completed Day 5 audit:

1. Pilot inclusion or exclusion must be supported by documented internal review.
2. OLD and NEW schema handling must follow the established separate-schema rules; do not automatically merge or map them.
3. Original filing statuses and filing types must be preserved, with any normalized grouping stored separately.
4. Annotation flags must be resolved internally using source evidence and documented annotation rules.
5. The 48 candidate-pair findings should inform leakage-aware dataset split design.
6. The gold/evaluation subset must remain separate from training data and be frozen after manual verification.
7. The Qwen-specific JSONL format and 3–4 representative formatted samples require senior review before model training.

These downstream items do not invalidate the completed duplicate and leakage investigation.

**Day 5 status: Duplicate and leakage audit completed. Expanded template similarity review completed. Raw dataset preserved. Day 3 split design remains a separate downstream activity.**