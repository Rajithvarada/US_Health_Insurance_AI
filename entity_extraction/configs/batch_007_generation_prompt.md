# Batch 007 – Synthetic Entity Extraction Data Generation Prompt

Generate exactly 75 unique synthetic insurance filing records.

## 1. Record IDs
- First ID: ENT00446
- Last ID: ENT00520
- IDs must be sequential without gaps or duplicates.

## 2. Output Format
Return exactly 75 JSONL records, one JSON object per line.

Every record must contain:
- id
- text
- entities

The entities object must contain exactly these 13 keys:
jurisdiction, product, product_type, company_name, filing_id,
filing_type, filing_status, toi, sub_toi, submission_date,
requested_effective_date, disposition_date, state_tracking_number.

All entity values must be strings. Use "" when absent.

## 3. Extraction Rules
- Extract only information explicitly supported by the source text.
- Never infer or invent entity values.
- Preserve explicitly stated names and identifiers.
- Normalize unambiguous dates to YYYY-MM-DD.
- Normalize state names, filing types and statuses consistently.
- filing_id: Extract explicitly identified filing IDs or SERFF identifiers.
- state_tracking_number: Populate only when explicitly identified as a State Tracking Number, state tracking number, or STN.
- filing_type: Extract explicitly stated Rate, Form, Rule, or combinations.
- filing_status: Use Pending, Approved, Rejected, or Withdrawn only when supported.
- submission_date: Use the date explicitly associated with submission or filing.
- requested_effective_date: Use the explicitly requested or proposed effective date.
- disposition_date: Use only a date explicitly associated with approval, rejection, or withdrawal. Never use a pending or review date.
- product: Extract a specifically named insurance product or program.
- company_name: Extract an explicitly named insurance company, not a regulator or agency.
- toi and sub_toi: Extract only explicitly stated classification labels or codes.
- product_type: Populate Personal or Commercial only when the source explicitly states the category and clearly links it to the insurance product. Never infer it from product names, TOI, or company names.

## 4. Coverage Requirements
Create diverse examples with these minimum targets:

- At least 35 records with explicitly stated TOI.
- At least 25 records with explicitly stated Sub-TOI.
- At least 25 records with requested effective dates.
- 15–20 records with explicitly supported product_type values.
- At least 5 records where all 13 entity values are empty.
- Include varied filing IDs, filing types, filing statuses, submission dates, disposition dates, and state tracking numbers.
- Include single-entity, multiple-entity, and sparse-entity examples.
- Include different US jurisdictions and insurance product lines.

### Special product_type guidance
For 15–20 records, explicitly state the product category in the source sentence itself.

Examples of clear wording:
- "The insurer explicitly classified the auto insurance product as Personal."
- "The filing identifies the commercial property insurance product as Commercial."

These are examples of wording only. Create varied, natural sentences.
Do not label product_type unless the source text clearly supports it.

## 5. Data Quality
- Use fictional company names, products, filing identifiers, and tracking numbers.
- Do not copy or closely reproduce earlier batch records.
- Avoid repetitive sentence templates.
- Every populated entity must be supported by its source text.
- Do not assign generic tracking IDs to state_tracking_number.
- Do not assign pending dates to disposition_date.
- Keep source text natural and grammatically clear.
- Follow the existing annotation guidelines exactly.

## 6. Final Checks
Before returning the output:
1. Exactly 75 records.
2. Sequential IDs from ENT00446 through ENT00520.
3. No duplicate IDs or duplicate inputs.
4. Exactly 13 entity keys in every record.
5. All entity values are strings.
6. Every populated value is supported by the source text.
7. Coverage targets are met.
8. No extra headings, explanations, or Markdown fences in the JSONL output.

Return the complete 75-record JSONL dataset only.
