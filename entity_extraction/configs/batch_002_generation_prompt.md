# Batch 002 – Gemini Data Generation Prompt

Generate exactly 75 synthetic insurance entity-extraction examples.

## Record IDs
Start: ENT00071
End: ENT00145

## Output format
Return valid JSONL only.
One JSON object per line.
No Markdown fences, explanations, comments, or extra text.

Each record must have:
- id
- text
- entities

## Required entity keys
Every entities object must contain exactly these 13 keys:

jurisdiction
product
product_type
company_name
filing_id
filing_type
filing_status
toi
sub_toi
submission_date
requested_effective_date
disposition_date
state_tracking_number

All values must be strings.
Use an empty string when an entity is not explicitly present.

## Critical annotation rules

1. Extract only information explicitly stated in the text.
2. Never infer an entity from a company name, product name, or surrounding context.
3. product_type must be explicitly linked to the insurance product.
4. Examples of valid product_type evidence:
   - "the Personal Auto Insurance product"
   - "the Commercial Property Insurance product"
   - "a Personal Umbrella insurance product"
   - "a Commercial General Liability insurance product"
5. Do not label words such as Personal or Commercial as product_type when they only occur in a company name, filing type, or unrelated phrase.
6. Keep product and TOI separate. A named insurance program/product belongs in product only when explicitly presented as a product name. Insurance classification lines such as Commercial Auto or Inland Marine belong in TOI when used that way.
7. Keep TOI and Sub-TOI separate.
8. filing_id and state_tracking_number are separate fields. Do not interchange them.
9. filing_type may be Rate, Form, Rule, or an explicitly stated combination.
10. filing_status may be Approved, Rejected, Pending, or another explicitly stated status.
11. A Pending status date or "as of" date must not be assigned to disposition_date.
12. disposition_date is populated only when the text explicitly gives a date associated with an approval, rejection, or other final disposition.
13. submission_date and requested_effective_date must be assigned only when their meanings are explicit.
14. Normalize unambiguous dates to YYYY-MM-DD.
15. Use fictional company names, product names, and filing identifiers. Do not use real personal information or claim these are real regulatory filings.
16. Include examples with no target entities; all entity values should then be empty strings.
17. Do not fabricate missing values merely to fill fields.

## Coverage requirements

Across the 75 records:
- Include a useful variety of US jurisdictions.
- Include a mixture of Personal and Commercial insurance examples.
- Include approximately 15–20 examples where product_type is explicitly stated and correctly linked to the product.
- Include examples where product_type is absent and must remain empty.
- Include a variety of products, TOI and Sub-TOI values.
- Include filing IDs and state tracking numbers, sometimes both and sometimes only one.
- Include submission dates, requested effective dates, and disposition dates in varied combinations.
- Include Approved, Rejected, and Pending statuses.
- Include Rate, Form, and Rule filing types.
- Include multi-entity examples and sparse examples.
- Include approximately 5 examples with no target entities.

## Quality requirements

- IDs must be sequential from ENT00071 through ENT00145, with no gaps or duplicates.
- Every record must have exactly the 13 required entity keys.
- Every entity value must be a string.
- The text and its entity labels must agree exactly in meaning.
- Do not copy the same sentence pattern repeatedly.
- Do not repeat records from earlier batches.
- Do not claim that generated records are human-verified ground truth.

Return exactly 75 JSONL records.
