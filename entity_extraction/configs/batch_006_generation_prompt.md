\# Batch 006 – Synthetic Entity Extraction Data Generation Prompt



Generate exactly 75 unique synthetic insurance filing records.



\## 1. Record IDs

\- First ID: ENT00371

\- Last ID: ENT00445

\- IDs must be sequential with no gaps or duplicates.



\## 2. Output Format

Return exactly 75 JSONL records, one JSON object per line.



Each record must follow this structure:



{

&#x20; "id": "ENT00371",

&#x20; "text": "Source sentence containing insurance filing information.",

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



Every record must contain exactly these 13 entity keys. All entity values must be strings. Use an empty string when an entity is absent.



\## 3. Entity Extraction Rules

\- Extract only information explicitly supported by the source text.

\- Do not infer entities from company names, abbreviations, tracking number prefixes, or general knowledge.

\- Preserve the explicitly stated entity names and identifiers.

\- Normalize dates to YYYY-MM-DD.

\- `filing\_type`: Extract Rate, Form, Rule, or their explicitly stated combinations.

\- `filing\_status`: Use Pending, Approved, Rejected, or Withdrawn only when clearly supported by the source.

\- `submission\_date`: Date explicitly described as submitted or filed.

\- `requested\_effective\_date`: Date explicitly described as the requested, proposed, or intended effective date.

\- `disposition\_date`: Date explicitly associated with approval, rejection, or withdrawal. Do not use a Pending or review-status date as a disposition date.

\- `filing\_id`: Extract an explicitly identified filing ID or SERFF filing/tracking identifier.

\- `state\_tracking\_number`: Populate only when the text explicitly identifies it as a State Tracking Number, state tracking number, or STN. Generic labels such as "Tracking", "Tracking ID", or "tracking number" alone are insufficient.

\- `product\_type`: Populate Personal or Commercial only when explicitly stated and clearly linked to the insurance product. Do not infer it from a company name, TOI, filing type, or product name.

\- `toi` and `sub\_toi`: Extract explicitly stated insurance classification labels or codes. Do not invent classifications.

\- `product`: Extract a specifically named insurance product or program, not a generic phrase such as "insurance policy".



\## 4. Coverage Requirements

Create a diverse batch with particular attention to fields that had lower coverage in earlier batches.



\- Include at least 35 records with explicitly stated TOI values.

\- Include at least 25 records with explicitly stated Sub-TOI values.

\- Include at least 25 records with requested effective dates.

\- Include approximately 15–20 records with explicitly supported product\_type values.

\- Include a variety of filing IDs, filing types, statuses, submission dates, disposition dates, and state tracking numbers.

\- Include records with multiple entities and records with only a few entities.

\- Include at least 5 records where all 13 entity values are empty.

\- Include examples from different US states and a variety of insurance lines.



\## 5. Data Quality

\- Use fictional company names, products, filing identifiers, and tracking numbers.

\- Do not copy records from earlier batches.

\- Do not repeat the same sentence pattern for every record.

\- Ensure every populated entity value is supported by its corresponding source text.

\- Never assign a Pending date to disposition\_date.

\- Do not assign a generic tracking identifier to state\_tracking\_number.

\- Keep the source text natural and grammatically clear.



\## 6. Final Output Checks

Before returning the output:

1\. Verify exactly 75 records.

2\. Verify IDs run sequentially from ENT00371 through ENT00445.

3\. Verify all IDs are unique.

4\. Verify all records contain exactly 13 entity keys.

5\. Verify every entity value is a string.

6\. Verify every populated entity is supported by the source text.

7\. Verify no extra text, headings, Markdown fences, or explanations are included.



Return the complete 75-record JSONL dataset only.

