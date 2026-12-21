\# Batch 004 – Synthetic Entity Extraction Dataset Generation



Generate exactly 75 synthetic JSONL records for an insurance filing entity extraction task.



\## 1. Record IDs

\- First ID: ENT00221

\- Last ID: ENT00295

\- Exactly 75 records.

\- IDs must be sequential and unique.



\## 2. Entity Schema



Every record must contain exactly these 13 entity keys:



{

&#x20; "jurisdiction": "",

&#x20; "product": "",

&#x20; "product\_type": "",

&#x20; "company\_name": "",

&#x20; "filing\_id": "",

&#x20; "filing\_type": "",

&#x20; "filing\_status": "",

&#x20; "toi": "",

&#x20; "sub\_toi": "",

&#x20; "submission\_date": "",

&#x20; "requested\_effective\_date": "",

&#x20; "disposition\_date": "",

&#x20; "state\_tracking\_number": ""

}



\## 3. JSONL Format



Each line must be one independent JSON object:



{

&#x20; "id": "ENT00221",

&#x20; "text": "Source sentence here.",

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



\## 4. Entity Coverage Targets



Create diverse examples with approximately these coverage targets:



\- jurisdiction: 45–55 records

\- product: 35–45 records

\- product\_type: 20–30 records

\- company\_name: 60–70 records

\- filing\_id: 55–65 records

\- filing\_type: 35–45 records

\- filing\_status: 35–45 records

\- toi: 35–45 records

\- sub\_toi: 30–40 records

\- submission\_date: 30–40 records

\- requested\_effective\_date: 20–30 records

\- disposition\_date: 25–35 records

\- state\_tracking\_number: 25–35 records



These are approximate generation targets, not mandatory values. Do not fill an entity merely to meet a target.



\## 5. Important TOI and Sub-TOI Coverage



Increase the number of records containing explicitly stated TOI and Sub-TOI values.



Use varied insurance classification examples, such as:



\- Personal Auto – Private Passenger Auto

\- Commercial Auto – Truckers

\- Commercial General Liability – Products Liability

\- Commercial General Liability – Premises and Operations

\- Workers Compensation – Employers Liability

\- Inland Marine – Contractors Equipment

\- Inland Marine – Motor Truck Cargo

\- Commercial Property – Builders Risk

\- Commercial Property – Business Interruption

\- Homeowners – HO-3

\- Homeowners – HO-5

\- Dwelling Fire – DP-1

\- Dwelling Fire – DP-3

\- Personal Umbrella – Personal Umbrella

\- Businessowners – Office Building

\- Crime – Employee Theft

\- Surety – Contract Bond

\- Boiler and Machinery – Production Machinery



Only use these as illustrative classification examples. Do not invent a classification relationship if the sentence does not explicitly establish it.



\## 6. Strict Annotation Rules



\- Extract only values explicitly supported by the source sentence.

\- If an entity is absent, use an empty string.

\- Never infer jurisdiction from a state tracking number prefix.

\- Never infer product\_type from a company name.

\- Never infer product\_type from TOI or Sub-TOI.

\- product\_type must be explicitly connected to the named insurance product.

\- Keep product, product\_type, TOI, and Sub-TOI separate.

\- A filing ID and state tracking number must remain separate.

\- filing\_type may be Rate, Form, Rule, or combinations explicitly stated.

\- filing\_status must be one of Pending, Approved, Rejected, Withdrawn.

\- "received approval" may map to Approved.

\- "withdrew" or "withdrawn" may map to Withdrawn.

\- Pending status dates must not be assigned to disposition\_date.

\- disposition\_date must represent an explicitly stated approval, rejection, or withdrawal date.

\- Do not confuse submission\_date with requested\_effective\_date.

\- Dates must use YYYY-MM-DD format.

\- Keep entity values as strings.



\## 7. Dataset Diversity



Include:

\- Different US jurisdictions.

\- Fictional insurance companies and product names.

\- Different filing types and statuses.

\- Records with multiple entities.

\- Records with only a few entities.

\- At least 5 records with all 13 entity values empty.

\- Records with missing dates and missing identifiers.

\- Different sentence structures and wording patterns.



Do not reuse examples from earlier batches. Avoid repetitive templates.



\## 8. Important Quality Requirements



\- Every entity value must be supported by its input text.

\- Do not create unsupported annotations.

\- Do not add explanations or commentary.

\- Preserve all 13 keys in every record.

\- Use valid JSON on every line.

\- Do not use Markdown code fences.

\- Do not add headings or numbering to the output.



\## 9. Final Self-Check



Before returning:

1\. Verify exactly 75 records.

2\. Verify IDs run from ENT00221 to ENT00295.

3\. Verify no duplicate IDs.

4\. Verify every record has all 13 entity keys.

5\. Verify every entity value is a string.

6\. Verify dates use valid YYYY-MM-DD format.

7\. Verify all filing statuses are allowed values.

8\. Verify every populated entity is supported by the source sentence.

9\. Return the complete 75-line JSONL dataset only.

