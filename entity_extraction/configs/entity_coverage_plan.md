# Entity Coverage Plan

## Objective
Ensure all 13 entities receive sufficient and diverse coverage
within the planned 5,000-example dataset.

## 1. Entity Coverage Priorities

### High Priority - Low Pilot Coverage
- filing_id
- toi
- sub_toi
- submission_date
- requested_effective_date
- disposition_date
- state_tracking_number

### Medium Priority
- filing_status
- filing_type
- product_type
- company_name

### Coverage Monitoring
- jurisdiction
- product

Priority is based on the current 20-example pilot, not the final
dataset distribution.

## 2. Example Diversity
Include:
- Single-entity examples
- Two-entity examples
- Multiple-entity examples
- Examples with no extractable entities
- Examples with some entities absent
- Different sentence structures
- Different entity combinations

## 3. Ground-Truth Tracking
- Ground-truth examples are a subset of the 5,000 records.
- Track verification status for every record.
- Only manually reviewed and approved labels are ground truth.
- Do not treat automatically generated labels as verified.
- Keep evaluation records separate from training data when splitting.

## 4. Quality Requirements
- All records must follow the fixed 13-key schema.
- No unsupported entity values.
- No duplicate IDs.
- Detect exact and near-duplicate sentences.
- Check entity-wise positive and negative coverage.
- Review examples before accepting them.

## 5. Distribution Decisions
Exact entity counts and split ratios will be finalized
after reviewing the pilot, schema requirements, and
the intended use of the ground-truth subset.

Do not force equal entity counts when entities naturally
occur at different frequencies.
