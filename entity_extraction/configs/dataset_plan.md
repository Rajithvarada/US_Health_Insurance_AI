# Entity Extraction Dataset Plan

## 1. Objective
Build a high-quality dataset of approximately 5,000 examples
for insurance-related entity extraction.

## 2. Current Status
- Pilot examples created: 20
- Entity fields: 13
- Structural validation: Passed
- Automated annotation checks: Passed
- Initial annotation review: Completed

## 3. Dataset Design Requirements

### Entity Coverage
All 13 entities must have sufficient positive examples:
- jurisdiction
- product
- product_type
- company_name
- filing_id
- filing_type
- filing_status
- toi
- sub_toi
- submission_date
- requested_effective_date
- disposition_date
- state_tracking_number

### Example Diversity
Include:
- Different sentence structures
- Different query styles
- Different jurisdictions
- Different insurance products
- Different company names
- Different filing identifiers
- Different date formats where unambiguous
- Examples containing multiple entities
- Examples containing only a few entities
- Examples where some or all entities are absent

## 4. Data Quality Rules
- Every record must have a unique ID.
- Every record must contain all 13 entity keys.
- Missing entities must use empty strings.
- Entity values must be supported by the input.
- Avoid duplicate and near-duplicate examples.
- Review generated annotations before acceptance.
- Maintain consistent normalization rules.

## 5. Evaluation and Data Splitting
- Keep training, validation, and test data separate.
- Prevent duplicate or template leakage across splits.
- Preserve an untouched final test set.
- Confirm the intended use of the 700-800 ground-truth examples
  before finalizing the split.
- Do not use test examples for training or tuning.

## 6. Generation Strategy
1. Validate the 20-example pilot.
2. Improve rare-entity coverage.
3. Generate a small additional batch.
4. Review and validate that batch.
5. Expand dataset in controlled batches.
6. Perform duplicate and leakage checks.
7. Finalize dataset splits.
8. Train and evaluate the model.

## 7. Performance Goal
Target F1-score: 93-95%, as an experimental goal only.
Report actual evaluation results without modifying or inventing metrics.

## 8. Important Note
This is a provisional practice schema.
The actual company entity definitions and confidential requirements
must be confirmed before treating this schema as final.
