\# Day 3 – Missing ID Investigation Report



\## 1. Objective

Investigate the missing Entity Extraction record IDs ENT00896–ENT00925 (30 IDs) and identify whether original records can be recovered from available project files and backups.



\## 2. Missing ID Range

\- First missing ID: ENT00896

\- Last missing ID: ENT00925

\- Total missing IDs: 30



\## 3. Investigation Performed



The following locations were checked:



1\. `entity\_extraction\\data\\raw` – Primary batch files and available backups.

2\. `entity\_extraction\\data\\processed` – No matching records found.

3\. `entity\_extraction\\data\\audit` – No matching records found.

4\. Project-level `backups` – Available files were QA dataset backups.

5\. Project-level `data\\generated` – Available files were related to QA data generation and review.

6\. Project-level archives – Identified archive contained QA records, not Entity Extraction records.

7\. `entity\_extraction\\experiments`, `outputs`, and `reports` – No files found.

8\. `entity\_extraction\\src` and `prompts` – Scripts and prompt files inspected; no missing record data identified.



A targeted search for the missing IDs in the raw folder and available ZIP archive returned no matches.



\## 4. Dataset Inventory Findings



| Category | Records |

|---|---:|

| OLD schema | 2,150 |

| NEW schema | 2,775 |

| B013 quarantine | 75 |

| Total raw records | 5,000 |

| Missing ID range | 30 IDs |



\## 5. Investigation Conclusion



The 30 records could not be recovered from the project locations and backup sources inspected.



Their original content must not be fabricated, inferred, or recreated using synthetic replacements under the same IDs.



The missing ID range will remain documented as an unresolved sequence gap until an original source is discovered.



\## 6. Data Integrity Decision



\- Preserve all original raw batch files.

\- Do not renumber existing records.

\- Do not create replacement records for missing IDs.

\- Keep B013 quarantined because it uses a different entity structure.

\- Preserve the existing 5,000-record inventory.

\- Resolve the canonical OLD versus NEW schema before dataset consolidation and training.



\## 7. Next Steps



1\. Confirm the canonical entity schema with the senior reviewer.

2\. Review representative OLD and NEW schema records.

3\. Finalize the treatment of B013.

4\. Plan dataset consolidation without overwriting original files.

5\. Perform semantic annotation review and duplicate/template leakage checks.



\*\*Status:\*\* Missing ID investigation completed for the currently inspected project sources. Recovery remains unresolved.

