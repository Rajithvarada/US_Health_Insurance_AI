\# Batch 008 – Synthetic Entity Extraction Data Generation Prompt



Generate exactly \*\*75 unique synthetic US insurance filing records\*\*.



\## 1. Record IDs

\- First ID: ENT00521

\- Last ID: ENT00595

\- IDs must be sequential without gaps or duplicates.



\## 2. Output Format

Return exactly 75 JSONL records.

\- One JSON object per line.

\- No Markdown code fences.

\- No explanations before or after the records.



Every record must contain:

\- `id`

\- `text`

\- `entities`



The `entities` object must contain exactly these keys:



`jurisdiction`, `product`, `product\_type`, `company\_name`, `filing\_id`, `filing\_type`, `filing\_status`, `toi`, `sub\_toi`, `submission\_date`, `requested\_effective\_date`, `disposition\_date`, `state\_tracking\_number`



All entity values must be strings. Use `""` when information is absent. Never use null.



\## 3. Annotation Rules

\- Extract only information explicitly supported by the input text.

\- Never infer or invent entity values.

\- `product\_type` must be explicitly stated as Personal or Commercial. Do not infer it from a product name.

\- `company\_name` must identify the insurance company, not a regulator.

\- `filing\_id` must be an explicitly identified filing ID or SERFF number.

\- `state\_tracking\_number` must be explicitly identified as a state-assigned tracking number or STN. Do not confuse it with a filing ID.

\- `filing\_type` must be explicitly stated (Rate, Form, Rule, or a combination).

\- `filing\_status` must be explicitly stated (Pending, Approved, Rejected, Withdrawn).

\- `toi` and `sub\_toi` must be explicitly provided.

\- `submission\_date` means the date the filing was submitted.

\- `requested\_effective\_date` means the explicitly requested effective date.

\- `disposition\_date` means the explicit date the filing was approved, rejected, or withdrawn. Do not use a general record, logging, or review date.

\- Normalize dates to YYYY-MM-DD.

\- Normalize US state names and filing statuses consistently.

\- Preserve filing identifiers exactly.



\## 4. Diversity Requirements

Create varied, realistic synthetic filing descriptions:

\- Use different fictional insurance companies and product names.

\- Include a broad range of US jurisdictions.

\- Vary sentence structures and record lengths.

\- Include both short and detailed filing descriptions.

\- Vary which entities are present and absent.

\- Include some records with sparse information.

\- Include at least 5 records where all entity values are empty strings.

\- Avoid repetitive templates and near-duplicate text.



\## 5. Entity Coverage Targets

Across the 75 records, aim for:

\- TOI populated in at least 40 records.

\- Sub-TOI populated in at least 30 records.

\- Product type populated in at least 20 records, only when explicit.

\- Requested effective date populated in at least 25 records.

\- Submission date populated in at least 25 records.

\- Disposition date populated in at least 15 records, only when explicitly supported.

\- State tracking number populated in at least 15 records, only when explicitly identified.

\- Filing ID populated in at least 40 records.



Do not force values merely to meet the targets. Evidence-based empty values take priority.



\## 6. Synthetic Data Rules

\- All companies, products, filing IDs, and state tracking numbers must be fictional.

\- Do not use real personal information or confidential records.

\- Do not reuse records from Batches 001–007.

\- Avoid copying earlier sentence patterns.

\- Use plausible insurance filing scenarios across different states and insurance lines.



\## 7. Final Quality Checks

Before returning the output, verify:

1\. Exactly 75 records.

2\. IDs run sequentially from ENT00521 to ENT00595.

3\. No duplicate IDs or duplicate input texts.

4\. Every record has exactly `id`, `text`, and `entities`.

5\. Every entity object has exactly the 13 required keys.

6\. All entity values are strings.

7\. Every non-empty annotation is supported by the text.

8\. Dates are valid and normalized to YYYY-MM-DD.

9\. At least 5 records have all entity values empty.

10\. No extra text outside the JSONL records.



Return only the 75 JSONL records.

