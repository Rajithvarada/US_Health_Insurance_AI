# Entity Extraction Dataset Generation Plan

## 1. Dataset Objective
Prepare a total of 5,000 records for the insurance
entity extraction task using the provisional 13-entity schema.

## 2. Planned Dataset Composition
- Total target: 5,000 records
- Ground-truth subset: 700-800 records
- Remaining examples: 4,200-4,300 records
- Ground-truth records are included within the total 5,000.
- Ground-truth records must not be used for training.
- Confirm the exact evaluation usage and split with the senior.

## 3. Generation Approach
- Generate examples in manageable batches.
- Use diverse sentence structures and entity combinations.
- Include single-entity and multi-entity examples.
- Include examples where some or all entities are absent.
- Include realistic variations in identifiers and dates.
- Follow the approved schema and annotation guidelines.
- Do not invent confidential company-specific information.

## 4. Record Requirements
Every record must contain:
- A unique record ID
- An input text
- All 13 entity keys in the expected output
- String values for every entity
- Empty strings for absent entities
- Generation and verification metadata

## 5. Quality Control
For each batch:
1. Validate JSON structure.
2. Validate all required entity keys.
3. Check value types and empty-value rules.
4. Detect duplicate IDs and duplicate inputs.
5. Check whether labels are supported by input text.
6. Review annotations manually.
7. Track entity-wise coverage.

## 6. Ground-Truth Management
- Track ground-truth records separately using metadata.
- Ground-truth labels require manual verification.
- Do not automatically treat generated labels as ground truth.
- Keep the ground-truth subset out of training.
- Avoid overlap or leakage between evaluation and training records.

## 7. Generation Batches
- Start with a small test batch.
- Inspect quality before increasing batch size.
- Generate and validate subsequent batches.
- Maintain batch-level generation and validation reports.
- Do not generate all 5,000 records in one uncontrolled run.

## 8. Final Acceptance
The dataset is ready only after:
- All records pass structural validation.
- Annotation quality has been reviewed.
- Duplicate checks are completed.
- Entity coverage is inspected.
- Ground-truth records are verified.
- Training and evaluation separation is confirmed.

The target F1-score of 93-95% is an experimental goal,
not a guaranteed result.
