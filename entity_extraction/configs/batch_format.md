# Entity Extraction Batch Format

## 1. Storage Format
- Use JSON Lines (JSONL).
- Each line must contain exactly one JSON record.
- Keep the existing pilot record structure.

## 2. Record Structure

{
  "id": "ENT00021",
  "text": "Example input sentence.",
  "entities": {
    "jurisdiction": "",
    "product": "",
    "product_type": "",
    "company_name": "",
    "filing_id": "",
    "filing_type": "",
    "filing_status": "",
    "toi": "",
    "sub_toi": "",
    "submission_date": "",
    "requested_effective_date": "",
    "disposition_date": "",
    "state_tracking_number": ""
  }
}

## 3. Record Rules
- Every record must have id, text, and entities.
- All 13 entity keys are mandatory.
- All entity values must be strings.
- Use empty strings for absent entities.
- IDs must be unique across the complete dataset.
- Do not change the existing pilot format.

## 4. Batch Management
Maintain a separate batch manifest containing:
- batch_id
- record_id range
- generation method
- creation date
- record count
- verification status

## 5. Quality Control
Validate every batch before merging it into the master dataset.
Do not mark generated annotations as verified without manual review.

## 6. Ground-Truth Handling
Track ground-truth records separately in the manifest.
Do not include ground-truth records in training data.
