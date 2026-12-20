\# Day 4 – Dataset Consolidation Audit Report



\## 1. Objective



Inspect existing processed datasets and the Qwen SFT conversion pipeline to understand their structure, source records, consistency, and training readiness.



The purpose is to prepare a safe consolidation strategy for the complete 5,000-record Entity Extraction dataset without modifying existing source or processed files.



\## 2. Existing Processed Dataset Inventory



Location: `entity\_extraction/data/processed/`



| Dataset | Records | Size (bytes) |

|---|---:|---:|

| entity\_dataset\_combined.jsonl | 425 | 237,535 |

| entity\_dataset\_qwen\_sft.jsonl | 425 | 1,214,960 |



Both datasets contain 425 records.



The existing combined dataset represents records from B001–B006, using the OLD schema.



\## 3. Combined Dataset Structure Audit



File: `entity\_dataset\_combined.jsonl`



The first two records were inspected.



Record structure:



\- `id`

\- `text`

\- `entities`



Findings:



\- Uses the OLD 13-field entity schema.

\- All entity values use strings.

\- Missing values use empty strings.

\- Dates use ISO `YYYY-MM-DD` format.

\- IDs begin at ENT00021.



\### ID integrity results



| Check | Result |

|---|---:|

| Total IDs | 425 |

| Unique IDs | 425 |

| Duplicate IDs | 0 |

| Missing IDs within ENT00021–ENT00445 | 0 |

| First ID | ENT00021 |

| Last ID | ENT00445 |



All 425 IDs are sequential and unique.



\## 4. Qwen SFT Dataset Structure Audit



File: `entity\_dataset\_qwen\_sft.jsonl`



The first two records were inspected.



The dataset uses the Qwen chat-template structure:



1\. System message – extraction instructions.

2\. User message – original insurance filing text.

3\. Assistant message – expected JSON entity output.

4\. End-of-message tokens.



The existing Qwen SFT dataset uses:

\- Qwen2.5-1.5B-Instruct format.

\- OLD 13-field schema.

\- OLD schema system prompt.

\- One formatted text field per record.



Record IDs are not retained in the formatted SFT text.



\## 5. Qwen SFT Conversion Script Audit



Script inspected:



`entity\_extraction/src/prepare\_qwen\_sft\_dataset.py`



\### Existing conversion configuration



| Component | Configuration |

|---|---|

| Model | Qwen/Qwen2.5-1.5B-Instruct |

| Input | entity\_dataset\_combined.jsonl |

| System prompt | entity\_extraction\_system\_prompt.txt |

| Tokenizer | AutoTokenizer |

| Formatting | tokenizer.apply\_chat\_template() |

| Output | entity\_dataset\_qwen\_sft.jsonl |



\### Existing script checks



\- Reads source JSONL records.

\- Checks for empty input text.

\- Checks duplicate record IDs.

\- Creates system, user, and assistant messages.

\- Applies the Qwen chat template.

\- Writes formatted JSONL output.

\- Checks source and converted record counts.



\### Identified limitations



1\. The script overwrites the existing Qwen SFT output file.

2\. It currently expects the OLD schema.

3\. It does not independently validate all 13 entity keys before conversion.

4\. It checks record IDs but does not retain them in the SFT output.

5\. It does not explicitly check maximum token length.

6\. It does not currently support a separate NEW-schema conversion workflow.



The existing script must not be run against the existing output until a backup or separate output destination is configured.



\## 6. Source-to-Qwen Consistency Verification



A complete record-by-record comparison was performed.



The comparison checked:

\- Source record count.

\- Qwen SFT record count.

\- Source text inside each corresponding Qwen record.

\- Expected entity JSON inside each corresponding Qwen record.



\### Results



| Metric | Result |

|---|---:|

| Source records | 425 |

| Qwen records | 425 |

| Fully matched records | 425 |

| Failed records | 0 |

| Overall match | PASS |



All 425 records passed the source-text and expected-output consistency comparison.



This verifies the existing conversion correspondence, not the semantic correctness of the original annotations.



\## 7. Qwen Token-Length Audit



Tokenizer:



`Qwen/Qwen2.5-1.5B-Instruct`



Maximum training sequence length currently configured: 1,024 tokens.



\### Results



| Metric | Result |

|---|---:|

| Total records | 425 |

| Minimum tokens | 527 |

| Maximum tokens | 723 |

| Average tokens | 608.98 |

| Records above 1,024 | 0 |

| Records above 2,048 | 0 |



All existing 425 records are within the configured 1,024-token limit.



No records exceeded the configured sequence-length threshold.



The final consolidated dataset must undergo a fresh token-length audit after conversion.



\## 8. Existing Dataset Limitations



The existing 425-record datasets are a previously processed subset, not the complete 5,000-record project dataset.



The existing processed datasets:

\- Use the OLD schema.

\- Cover ENT00021–ENT00445.

\- Do not represent the NEW schema records.

\- Do not resolve the missing ID range ENT00896–ENT00925.

\- Do not include the quarantined B013 records.



The existing Qwen SFT dataset must not be treated as the final training dataset.



\## 9. Consolidation Risks



| Risk | Required action |

|---|---|

| OLD and NEW schema differences | Obtain canonical schema approval |

| B013 different structure | Keep quarantined pending decision |

| Missing 30 IDs | Preserve unresolved status |

| Existing SFT overwrite | Use a separate output file |

| ID traceability loss | Maintain source-to-SFT mapping |

| Annotation errors | Perform semantic and manual review |

| Sequence truncation | Recheck final token lengths |

| Duplicate or overlapping data | Perform exact and near-duplicate checks |



\## 10. Recommended Final Dataset Architecture



The final workflow should be:



1\. Preserve original raw batch files.

2\. Resolve canonical schema and annotation guidelines.

3\. Determine B013 treatment.

4\. Maintain the missing ID range as unresolved unless genuine source records are recovered.

5\. Prepare a separately versioned canonical JSONL dataset.

6\. Validate exact entity keys, types, IDs, and JSON structure.

7\. Perform semantic annotation review.

8\. Create approved training, validation, and ground-truth evaluation splits.

9\. Convert eligible records into Qwen chat format using a separate conversion script and output file.

10\. Retain source ID traceability through a separate mapping or metadata file.

11\. Validate Qwen conversion correspondence and token lengths.

12\. Obtain required review and approval before model training.



The target remains 5,000 total records, including the planned 700–800 manually verified ground-truth records, not additional records.



\## 11. File Preservation



The following existing files were inspected but not modified:



\- `entity\_dataset\_combined.jsonl`

\- `entity\_dataset\_qwen\_sft.jsonl`

\- `prepare\_qwen\_sft\_dataset.py`

\- `entity\_extraction\_system\_prompt.txt`



The audit was read-only.



\## 12. Day 4 Conclusion



The existing 425-record combined dataset and 425-record Qwen SFT dataset were inspected.



All 425 records passed source-to-Qwen content consistency verification. The existing records have unique sequential IDs, and their token lengths fall within the configured 1,024-token limit.



The existing conversion script is functional for its current OLD-schema dataset but is not yet suitable as the final 5,000-record conversion pipeline without modifications.



The final training dataset must be prepared separately after schema approval, data consolidation, semantic review, and split planning.



\*\*Day 4 dataset consolidation audit completed. Final consolidation and model training remain pending.\*\*

