\# Batch 005 – Synthetic Entity Dataset Generation Prompt



Generate exactly 75 synthetic insurance filing records in JSONL format.



\## 1. Record ID Requirements

\- First ID: ENT00296

\- Last ID: ENT00370

\- Exactly 75 records.

\- Use sequential IDs.

\- Do not repeat IDs from previous batches.

\- Do not skip any ID.



\## 2. Output Format

Each line must contain exactly one valid JSON object with two fields:

\- `id`

\- `text`

\- `entities`



The `entities` object must contain exactly these 13 keys:



1\. jurisdiction

2\. product

3\. product\_type

4\. company\_name

5\. filing\_id

6\. filing\_type

7\. filing\_status

8\. toi

9\. sub\_toi

10\. submission\_date

11\. requested\_effective\_date

12\. disposition\_date

13\. state\_tracking\_number



All entity values must be strings. If an entity is not explicitly mentioned in the input text, use an empty string.



\## 3. Extraction Rules

\- Extract only information explicitly stated in the input text.

\- Never infer missing entities.

\- Do not infer jurisdiction from state abbreviations or tracking-number prefixes.

\- Extract company names whenever explicitly mentioned, even if the sentence is not directly about a filing.

\- `filing\_id` and `state\_tracking\_number` must be kept separate.

\- `filing\_type` may contain Rate, Form, Rule, or combinations explicitly stated.

\- `filing\_status` may contain Pending, Approved, Rejected, or Withdrawn when supported by the text.

\- `submission\_date` requires an explicit submitted/filed date.

\- `requested\_effective\_date` requires an explicitly requested effective date.

\- `disposition\_date` requires an explicit approval, rejection, withdrawal, or other final disposition date. Do not use a Pending-status date.

\- `product\_type` must be populated only when Personal or Commercial is explicitly linked to the insurance product. Do not infer it from company names, filing types, TOI, or generic policy descriptions.

\- Do not use generic phrases such as "homeowners policy", "coverage", "endorsement", or "insurance program" as product\_type.

\- For `toi` and `sub\_toi`, use only explicitly stated classifications. Do not invent or infer classification codes. If uncertain whether a code belongs in sub\_toi, leave it empty.



\## 4. Diversity Requirements

Include varied:

\- US jurisdictions

\- Fictional insurance companies

\- Fictional insurance product names

\- Filing IDs and state tracking numbers

\- Rate, Form, Rule, and combined filing types

\- Pending, Approved, Rejected, and Withdrawn statuses

\- Insurance lines and sub-lines

\- Submission and effective dates

\- Examples with missing entities

\- Examples with no extractable target entities



Include at least 15 records where `product\_type` is explicitly and correctly linked to a product as Personal or Commercial. Use varied wording.



\## 5. Quality Requirements

\- Every populated entity must be supported by the corresponding input text.

\- Use fictional companies, products, IDs, and filing details.

\- Avoid duplicate or nearly identical sentences.

\- Include realistic variation in sentence structure.

\- Dates should be consistent and use ISO format in the entity output: YYYY-MM-DD.

\- Ensure the input text and entity annotations agree exactly in meaning.

\- Keep all 13 keys in every record.



\## 6. Final Output

Return only the 75 JSONL records.

Do not include Markdown fences, explanations, numbering, headings, or comments.

Before returning, verify:

\- IDs run from ENT00296 through ENT00370.

\- Exactly 75 records exist.

\- All IDs are unique.

\- Every record has all 13 entity keys.

\- All entity values are strings.

\- Empty values are represented as "".

