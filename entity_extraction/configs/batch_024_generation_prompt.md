

\# Batch 024 – Synthetic Entity Extraction Data Generation Prompt



Generate exactly \*\*75 unique synthetic US health insurance filing records\*\*.



\## 1. Record IDs



\- First ID: ENT01751

\- Last ID: ENT01825

\- IDs must be sequential without gaps or duplicates.



\## 2. Output Format



Return exactly 75 JSONL records.



\- One JSON object per line.

\- No Markdown code fences.

\- No explanations before or after the records.



Every record must contain exactly:

\- id

\- text

\- entities



The entities object must contain exactly these 13 keys:



jurisdiction, product, product\_type, company\_name, filing\_id, filing\_type, filing\_status, toi, sub\_toi, submission\_date, requested\_effective\_date, disposition\_date, state\_tracking\_number



All entity values must be strings. Use "" when information is absent. Never use null.



\## 3. Annotation Rules



\- Extract only information explicitly supported by the record text.

\- Never infer or invent entity values.

\- product\_type: Use Personal or Commercial only when explicitly supported by the text. Do not infer from company name.

\- company\_name: Identify the insurer, not the regulator.

\- filing\_id: Extract an explicitly identified filing ID or SERFF Tracking Number.

\- state\_tracking\_number: Extract only when explicitly identified as a state tracking number or STN. Never confuse it with filing\_id.

\- filing\_type: Extract only explicitly identified Rate, Form, Rule, or combinations. Normalize combinations in this order: Rate, Form, Rule.

\- filing\_status: Normalize statuses consistently:

&#x20; - Under Review → Pending

&#x20; - Submitted → Pending only when explicitly stated as the filing status

&#x20; - Disapproved → Rejected

&#x20; - Approved → Approved

&#x20; - Rejected → Rejected

&#x20; - Withdrawn → Withdrawn

&#x20; - Do not infer Pending merely from the verb "submitted".

\- toi and sub\_toi: Extract only explicitly provided classifications.

\- submission\_date: The actual filing submission date, not a received, logged, or review date.

\- requested\_effective\_date: Extract only an explicitly requested, proposed, intended, or stated effective date.

\- disposition\_date: Extract only an explicitly dated approval, rejection, or withdrawal event. A status "as of" date alone is insufficient.

\- Normalize dates to YYYY-MM-DD.

\- Use full US state names for jurisdiction.

\- Preserve filing identifiers exactly.

\- Do not add extra entity keys.



\## 4. Diversity Requirements



Create varied, realistic synthetic US health insurance filing descriptions.



\- Use varied fictional insurance company names and product names.

\- Include a broad range of US jurisdictions.

\- Vary sentence structures and record lengths.

\- Include both short and detailed filing descriptions.

\- Vary which entities are present and absent.

\- Include some records with sparse information.

\- Include at least 5 records where all 13 entity values are empty strings.

\- Avoid repetitive templates and near-duplicate text.

\- Ensure every record is internally consistent.



\## 5. Entity Coverage Targets



Across the 75 records, aim for:



\- TOI populated in at least 40 records.

\- Sub-TOI populated in at least 30 records.

\- Product type populated in at least 20 records, only when explicitly supported.

\- Requested effective date populated in at least 25 records.

\- Submission date populated in at least 25 records.

\- Disposition date populated in at least 15 records, only when explicitly supported.

\- State tracking number populated in at least 15 records, only when explicitly identified.

\- Filing ID populated in at least 40 records.



Do not force values merely to meet the targets. Evidence-based empty values take priority.



\## 6. Synthetic Data Rules



\- All companies, products, filing IDs, and state tracking numbers must be fictional.

\- Do not use real personal information or confidential records.

\- Do not reuse records from Batches 001–023.

\- Avoid copying earlier sentence patterns.

\- Use plausible insurance filing scenarios across different states and insurance lines.

\- Do not present synthetic records as authentic government filing records.



\## 7. Final Quality Checks



Before returning the output, verify:



1\. Exactly 75 records.

2\. IDs run sequentially from ENT01751 to ENT01825.

3\. No duplicate IDs or duplicate input texts.

4\. Every record has exactly id, text, and entities.

5\. Every entity object has exactly the 13 required keys.

6\. All entity values are strings.

7\. Every non-empty annotation is supported by the text.

8\. Dates are valid and normalized to YYYY-MM-DD.

9\. At least 5 records have all entity values empty.

10\. No extra text outside the JSONL records.



Return only the 75 JSONL records.



