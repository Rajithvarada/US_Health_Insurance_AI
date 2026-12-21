# Batch 001 – Annotation Review Report

## 1. Batch Information

- Batch ID: BATCH_001
- Record range: ENT00021–ENT00070
- Total records: 50
- Data format: JSONL
- Data type: Synthetic practice examples
- Schema: Provisional 13-entity schema

## 2. Automated Validation

- Structural validation: PASSED
- Unique record IDs: 50
- Entity schema errors: 0
- Annotation quality checker errors: 0
- Annotation quality checker warnings: 0

Note: Automated validation does not prove semantic correctness.

## 3. Manual Semantic Review

All 50 records were reviewed in groups of 10.

- ENT00021–ENT00030: Reviewed
- ENT00031–ENT00040: Reviewed
- ENT00041–ENT00050: Reviewed
- ENT00051–ENT00060: Reviewed
- ENT00061–ENT00070: Reviewed

Review outcome:
- Records reviewed: 50
- Remaining known corrections: 0

This was an assistant-assisted review of the supplied records, not independent domain-expert certification.

## 4. Issues Identified and Corrections

1. ENT00029:
   - Issue: filing_type was labeled Rate instead of Rate and Rule.
   - Fix: Corrected the filing_type value.

2. ENT00033, ENT00038, ENT00062:
   - Issue: Pending status dates were incorrectly assigned to disposition_date.
   - Fix: Set disposition_date to an empty string.

3. ENT00026, ENT00029, ENT00036, ENT00040, ENT00041, ENT00047, ENT00053, ENT00057, ENT00063:
   - Issue: product_type was inferred from company names.
   - Fix: Set product_type to an empty string because the product category was not explicitly stated.

4. ENT00023:
   - Issue: Commercial described the Form submission, not an explicitly stated product category.
   - Fix: Set product_type to an empty string.

5. Date validation:
   - Issue: The quality checker initially flagged normalized ISO dates as mismatches against natural-language dates.
   - Fix: Updated the checker to recognize natural-language date formats as well as ISO dates.
   - Result: 0 warnings after rerunning the checker.

6. PowerShell entity key count:
   - Issue: The initial property-count expression produced false key-count errors.
   - Fix: Used @($record.entities.PSObject.Properties).Count to count properties correctly.

## 5. Data Coverage Observation

- product_type has no populated values in this batch after correcting unsupported inferences.
- Future batches should include explicit product-category examples.
- No entity should be inferred from company names, filing types, or unrelated context.

## 6. Final Status

Batch 001 automated validation: PASSED
Batch 001 manual review: COMPLETED
Known outstanding annotation corrections: 0

Important:
- These are synthetic practice records, not real regulatory filings.
- This report does not certify the data as official ground truth.
- The entity schema remains provisional until the actual authorized schema is confirmed.
- Batch 001 is not automatically part of the 700–800 ground-truth subset.
