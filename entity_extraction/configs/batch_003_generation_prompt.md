

\# Batch 003 – Synthetic Entity Extraction Dataset Generation Prompt



\## 1. Objective



Generate exactly 75 diverse, realistic synthetic insurance filing records for an entity extraction dataset.



These records are for practice and training-data preparation. They must not be represented as real insurance filings or verified ground truth.



\## 2. Record IDs



\- First ID: ENT00146

\- Last ID: ENT00220

\- Exactly 75 records.

\- Every ID must be unique and sequential.

\- Do not reuse IDs from previous batches.



\## 3. Required JSONL Structure



Each line must contain one valid JSON object:



{

&#x20; "id": "ENT00146",

&#x20; "text": "Input sentence containing insurance filing information.",

&#x20; "entities": {

&#x20;   "jurisdiction": "",

&#x20;   "product": "",

&#x20;   "product\_type": "",

&#x20;   "company\_name": "",

&#x20;   "filing\_id": "",

&#x20;   "filing\_type": "",

&#x20;   "filing\_status": "",

&#x20;   "toi": "",

&#x20;   "sub\_toi": "",

&#x20;   "submission\_date": "",

&#x20;   "requested\_effective\_date": "",

&#x20;   "disposition\_date": "",

&#x20;   "state\_tracking\_number": ""

&#x20; }

}



All 13 keys must appear in every record.

All entity values must be strings.

Use empty strings when information is absent.



\## 4. Strict Annotation Rules



1\. Extract only information explicitly supported by the input text.

2\. Never infer entities from company names, product names, or context.

3\. Do not invent missing values.

4\. Keep product and product\_type separate.

5\. Populate product\_type only when Personal or Commercial is explicitly associated with the insurance product.

6\. TOI and sub-TOI must represent explicitly stated insurance classifications.

7\. filing\_id and state\_tracking\_number must be kept separate.

8\. Extract filing\_type only when Rate, Form, Rule, or their combination is explicitly stated.

9\. Extract filing\_status only when a status is explicitly mentioned.

10\. Do not treat a Pending status date or an "as of" date as disposition\_date.



\## 5. Date Rules



\- submission\_date: date the filing was submitted.

\- requested\_effective\_date: date the filing is requested to become effective.

\- disposition\_date: date associated with an explicit approval, rejection, withdrawal, or other final disposition.

\- Do not confuse these three date fields.

\- Normalize dates to YYYY-MM-DD.

\- If the date's meaning is unclear, leave the corresponding field empty.



\## 6. Coverage and Diversity Targets



Across the 75 records, aim for:



\- Different US jurisdictions.

\- Personal and Commercial insurance products.

\- Multiple insurance TOI and sub-TOI classifications.

\- Rate, Form, Rule, and combined filing types.

\- Pending, Approved, Rejected, and Withdrawn statuses where appropriate.

\- Different submission and requested effective dates.

\- Explicit disposition dates where a final status is described.

\- Filing IDs and state tracking numbers in varied formats.



Give additional attention to fields with lower coverage in earlier batches:



\- sub\_toi

\- requested\_effective\_date

\- state\_tracking\_number

\- disposition\_date

\- product

\- product\_type



These are coverage targets, not mandatory values for every record. Never force an entity into a record when the text does not support it.



Include at least 5 records with no target entities.



\## 7. Sentence Diversity



Vary sentence structures and information order.



Include:

\- Short filing descriptions.

\- Detailed filing narratives.

\- Sentences where some fields are missing.

\- Sentences containing multiple entities.

\- Sentences containing dates in different natural-language formats.

\- Examples where a filing status is present without a date.

\- Examples where a date is present but its purpose is clearly identified.



Avoid repetitive templates and duplicate scenarios.



\## 8. Fictional Data Requirements



Use clearly fictional company names, product names, filing IDs, and tracking numbers.



Do not copy real people's personal information or claim that fictional records are real regulatory filings.



\## 9. Output Requirements



\- Return exactly 75 JSONL records.

\- One JSON object per line.

\- No Markdown fences.

\- No explanations between records.

\- No missing entity keys.

\- No additional entity keys.

\- No trailing commas.

\- Ensure valid JSON escaping.

\- Ensure IDs run sequentially from ENT00146 through ENT00220.



\## 10. Final Self-Check



Before returning the output, verify:



1\. Exactly 75 records.

2\. IDs are unique and sequential.

3\. Every record has all 13 entity keys.

4\. All entity values are strings.

5\. Empty values are represented by "".

6\. Dates are normalized to YYYY-MM-DD.

7\. No unsupported inference is used.

8\. The input text supports every populated annotation.

9\. No duplicate records or near-identical sentences.



Return only the JSONL dataset.



