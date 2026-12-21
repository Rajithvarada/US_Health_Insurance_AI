

\# Batch 025 – Synthetic Entity Extraction Data Generation Prompt



Generate exactly \*\*75 unique synthetic US health insurance filing records\*\*.



\## 1. Record IDs



\- Batch number: 025

\- First ID: ENT01826

\- Last ID: ENT01900

\- IDs must be sequential without gaps or duplicates.

\- Generate exactly 75 records.



\## 2. Output Format



Return exactly 75 JSONL records.



\- One valid JSON object per line.

\- No Markdown code fences.

\- No explanations before or after the records.

\- Do not output Python code or lists/arrays.



Every record must contain exactly these 3 top-level keys:

\- id

\- text

\- entities



The entities object must contain exactly these 13 keys:



jurisdiction, product, product\_type, company\_name, filing\_id, filing\_type, filing\_status, toi, sub\_toi, submission\_date, requested\_effective\_date, disposition\_date, state\_tracking\_number



All entity values must be strings.

\- Use "" when information is absent.

\- Never use null, numbers, arrays, or objects as entity values.

\- Do not add extra entity keys.



\## 3. Strict Annotation Rules



Extract only information explicitly supported by the record text. Never infer or invent entity values.



\### jurisdiction

\- Extract the explicitly stated US state or jurisdiction.

\- Use full state names (for example, "North Carolina").

\- Do not infer a state from a city, company name, or product name.



\### product

\- Extract the explicitly named insurance product or plan.

\- Do not substitute a general insurance category for a product name.



\### product\_type

\- Allowed values: "Personal", "Commercial", or "".

\- Use Personal or Commercial only when explicitly supported by the text.

\- Examples of explicit support: "Personal policy", "Personal major medical plan", "Commercial group plan", "Commercial small group product".

\- Do not infer product\_type from company names, individual/group TOI codes, PPO/HMO labels, or product names alone.

\- If uncertain, use "".



\### company\_name

\- Extract the insurance company or insurer.

\- Do not extract the regulator, department, or state agency as the company.



\### filing\_id

\- Extract an explicitly identified Filing ID, Filing Number, or SERFF Tracking Number.

\- A SERFF Tracking Number belongs in filing\_id.

\- Preserve the identifier exactly as written.

\- Do not place an explicitly identified State Tracking Number here.



\### state\_tracking\_number

\- Extract only when explicitly identified as "State Tracking Number" or "STN".

\- Preserve the identifier exactly.

\- Never confuse it with a Filing ID or SERFF Tracking Number.

\- If no explicit STN is provided, use "".



\### filing\_type

\- Extract only explicitly identified filing types: Rate, Form, Rule.

\- Combinations must use this canonical order:

&#x20; "Rate, Form, Rule"

\- Examples:

&#x20; - Rate and Form → "Rate, Form"

&#x20; - Form and Rule → "Form, Rule"

&#x20; - Rate, Form, and Rule → "Rate, Form, Rule"

\- Do not infer filing\_type from words such as policy, update, revision, or product.



\### filing\_status

Normalize only explicitly stated filing statuses:

\- Under Review → Pending

\- Submitted → Pending, but only when explicitly stated as the filing status.

\- Disapproved → Rejected

\- Approved → Approved

\- Rejected → Rejected

\- Withdrawn → Withdrawn



Important:

\- The verb "submitted" does not automatically mean filing\_status is Pending.

\- A record saying a company "submitted a filing" without an explicit status must have filing\_status "".

\- Do not infer a status from dates or filing events.



\### toi and sub\_toi

\- Extract only explicitly stated official TOI and Sub-TOI classifications.

\- Preserve the classification codes and descriptions accurately.

\- Do not invent classifications based on product names or insurance categories.

\- If only one classification is stated, populate only that field.



\### submission\_date

\- Extract the actual filing submission date.

\- Phrases such as "filed on" or "submitted on" can support submission\_date when they clearly identify the filing date.

\- Do not use received dates, logged dates, review dates, or dates associated only with a status.

\- Do not assume a date is the submission date when its meaning is unclear.



\### requested\_effective\_date

\- Extract only an explicitly requested, proposed, intended, or stated effective date.

\- Do not infer it from other dates.

\- A plain effective date can be extracted when the text clearly presents it as the filing's intended effective date.



\### disposition\_date

\- Extract only an explicitly dated approval, rejection, disapproval, or withdrawal event.

\- Examples:

&#x20; - "approved on May 10, 2025"

&#x20; - "rejected on June 15, 2025"

&#x20; - "withdrawn on July 20, 2025"

\- A status described only as "Approved as of \[date]" or "Under Review as of \[date]" does not establish a disposition event date.

\- Do not use submission dates or requested effective dates as disposition dates.



\### Date format

\- Normalize all dates to YYYY-MM-DD.

\- Ensure dates are valid calendar dates.

\- Do not invent missing month or day values.



\## 4. Diversity Requirements



Create varied, realistic synthetic US health insurance filing descriptions.



\- Use fictional insurance company names and fictional insurance product names.

\- Include a broad range of US states and jurisdictions.

\- Include different insurance lines such as major medical, dental, vision, accident, critical illness, hospital indemnity, disability, stop-loss, long-term care, and Medicare Supplement.

\- Vary sentence structures, wording, and record lengths.

\- Include both short and detailed filing descriptions.

\- Vary which entities are present and absent.

\- Include sparse records with only a few supported details.

\- Include at least 5 records where all 13 entity values are empty strings.

\- For all-empty records, use generic notices, guidance descriptions, or administrative announcements that contain no extractable filing entities.

\- Avoid repetitive templates and near-duplicate descriptions.

\- Ensure every record is internally consistent.

\- Avoid contradictory product types, dates, filing statuses, or identifiers.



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



These are diversity targets, not permission to infer or fabricate annotations. Evidence-based empty values always take priority.



\## 6. Synthetic Data Rules



\- All companies, products, filing IDs, and state tracking numbers must be fictional.

\- Do not use real personal information or confidential records.

\- Do not reuse records from Batches 001–024.

\- Do not copy earlier record text or closely imitate previous sentence patterns.

\- Use plausible filing scenarios across different states and insurance lines.

\- Do not present synthetic records as authentic government filing records.

\- Do not claim that generated records are verified real-world filings.



\## 7. Final Quality Checks



Before returning the output, verify all of the following:



1\. Exactly 75 records are generated.

2\. IDs run sequentially from ENT01826 through ENT01900.

3\. No duplicate IDs.

4\. No duplicate record texts.

5\. Every record has exactly the top-level keys id, text, and entities.

6\. Every entities object has exactly the 13 required keys.

7\. All entity values are strings.

8\. Every non-empty annotation is explicitly supported by its record text.

9\. Filing IDs and State Tracking Numbers are correctly separated.

10\. Product type is not inferred from product names or TOI classifications.

11\. Filing status is normalized correctly without inferring Pending from the verb "submitted".

12\. Dates are valid and normalized to YYYY-MM-DD.

13\. At least 5 records have all 13 entity values set to empty strings.

14\. No extra text appears outside the JSONL records.



\## 8. Final Output Instruction



Return only the 75 JSONL records, beginning with ENT01826 and ending with ENT01900.



Do not omit records.

Do not include explanations, summaries, headings, or Markdown fences.



