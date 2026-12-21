from pathlib import Path
from datetime import date

report = """DAY 4 - GROUND-TRUTH REVIEW AND ADJUDICATION REPORT
====================================================

Project: US Health Insurance Entity Extraction
Review date: 2026-12-16
Dataset: 750-record test / ground-truth split
Status: PROVISIONAL - INTERNAL REVIEW

1. REVIEW COVERAGE
------------------
Total test records: 750
Source-to-annotation review coverage: 750/750
All-empty records separately adjudicated: 37
All-empty decisions: Accepted provisionally under working guidelines.

Note: Review coverage does not guarantee that every semantic ambiguity
has been resolved or that the dataset has senior approval.

2. CORRECTION SUMMARY
---------------------
Product_type corrections applied: 289
Product-name corrections applied: 5
Additional source-confirmed corrections applied: 4

Total actual field changes: 298

Additional corrections:
- ENT00323 state_tracking_number: blank -> MN-90412
- ENT00323 product: Fleet Tracker -> Commercial Fleet Tracker
- ENT03265 product: Peachtree Prime -> Peachtree Prime Medicare Advantage
- ENT04930 filing_type: blank -> Informational Filing

3. EXCEPTION ADJUDICATION
-------------------------
ENT01527:
- Field: disposition_date
- Decision: Retain 2024-08-05.
- Reason: Source explicitly says approval was received on August 5, 2024.
  September 18, 2024 is the date status was reported as Approved.
- Status: Resolved - retain current value.

ENT01751:
- Field: product_type
- Existing value: Commercial
- Conflicting evidence: Source describes Personal Comprehensive Major
  Medical plan, while TOI H15G and Sub-TOI H15G.003 indicate Group Health
  / Small Group Only.
- Decision: No change.
- Status: Unresolved; requires an approved classification rule.

4. FINAL ADJUDICATION REGISTER
------------------------------
Total register decisions: 300
Applied corrections: 298
Resolved - retained: 1
Unresolved: 1

Register:
data/audit/day4_final_adjudication_register.csv

5. FINAL INTEGRITY VALIDATION
-----------------------------
Original records: 750
Provisional records: 750
Unique IDs: 750
Schema validation: 750/750 PASS
Source text preservation: 750/750 PASS
All-empty records: 37
Authorized field changes: 298
Unauthorized changes: 0
ENT01527 retained: PASS
ENT01751 unchanged: PASS

Validation result: PASS

6. IMPORTANT FILES
------------------
Original test split (unchanged):
data/splits/test.jsonl

Provisional reviewed copy:
data/audit/day4_ground_truth_test_provisional.jsonl

Correction candidates:
data/audit/day4_correction_candidates.csv

Final adjudication register:
data/audit/day4_final_adjudication_register.csv

Exception log:
data/audit/day4_exception_log.csv

Exception log backup:
data/audit/day4_exception_log_before_final_adjudication_backup.csv

All-empty adjudication:
data/audit/day4_all_empty_adjudication.csv

7. PENDING BEFORE FINAL DATASET FREEZE
--------------------------------------
- Resolve ENT01751 using an approved product_type classification rule.
- Confirm outstanding schema and normalization decisions through the
  project's approval process.
- Complete final review of any remaining audit candidates, if present.
- Run final validation again after all approved decisions.
- Preserve the original test split unchanged.

8. CONCLUSION
-------------
Day 4 source-to-annotation review, correction application, adjudication
register creation, and integrity validation have passed.

The reviewed test copy remains PROVISIONAL, not senior-approved or
formally frozen. No changes were made to the original test.jsonl.

END OF REPORT
"""

path = Path("data/audit/day4_completion_report.txt")
path.write_text(report, encoding="utf-8")

assert path.exists()
assert path.stat().st_size > 0

print("REPORT CREATED:", path)
print("SIZE:", path.stat().st_size, "bytes")
print("STATUS: PROVISIONAL")
print("RESULT: PASS")
