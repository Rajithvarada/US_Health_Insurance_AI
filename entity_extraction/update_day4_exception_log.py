import csv
import os
from pathlib import Path

path = Path("data/audit/day4_exception_log.csv")
backup = Path("data/audit/day4_exception_log_before_final_adjudication_backup.csv")
temp = path.with_suffix(".tmp")

assert backup.exists(), "Backup file missing"

with path.open("r", encoding="utf-8-sig", newline="") as f:
    reader = csv.DictReader(f)
    columns = reader.fieldnames
    rows = list(reader)

required = [
    "record_id", "entity_field", "current_value", "proposed_value",
    "issue", "source_evidence", "decision", "status"
]
assert columns == required, f"Unexpected columns: {columns}"
assert len(rows) == 2, f"Expected 2 exception rows, got {len(rows)}"

by_id = {r["record_id"]: r for r in rows}
assert len(by_id) == 2
assert {"ENT01527", "ENT01751"} == set(by_id)

# ENT01527: retain the explicitly documented approval-received date
r = by_id["ENT01527"]
assert r["entity_field"] == "disposition_date"
assert r["current_value"] == "2024-08-05"

r["decision"] = (
    "Retain 2024-08-05: source explicitly states approval was received "
    "on August 5, 2024. September 18, 2024 is the date filing status "
    "was reported as Approved, not a replacement disposition date."
)
r["status"] = "Resolved - retain current value"

# ENT01751: conflicting source evidence; do not infer or change
r = by_id["ENT01751"]
assert r["entity_field"] == "product_type"

r["decision"] = (
    "Unresolved: source states Personal Comprehensive Major Medical, "
    "but TOI H15G and Sub-TOI H15G.003 indicate Group Health / Small Group Only. "
    "Retain current annotation pending an approved classification rule."
)
r["status"] = "Unresolved - no change"

with temp.open("w", encoding="utf-8-sig", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=columns)
    writer.writeheader()
    writer.writerows(rows)

# Verify temporary output before replacing current log
with temp.open("r", encoding="utf-8-sig", newline="") as f:
    checked = list(csv.DictReader(f))

assert len(checked) == 2
check = {r["record_id"]: r for r in checked}
assert check["ENT01527"]["status"] == "Resolved - retain current value"
assert check["ENT01751"]["status"] == "Unresolved - no change"

os.replace(temp, path)

print("EXCEPTION RECORDS:", len(checked))
print("ENT01527:", check["ENT01527"]["status"])
print("ENT01751:", check["ENT01751"]["status"])
print("BACKUP PRESERVED:", backup.exists())
print("RESULT: PASS")
