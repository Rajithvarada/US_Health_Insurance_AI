import csv, json
from pathlib import Path

base = Path("data/audit")
ledger_path = base / "day4_correction_candidates.csv"
original_path = Path("data/splits/test.jsonl")
provisional_path = base / "day4_ground_truth_test_provisional.jsonl"
output_path = base / "day4_final_adjudication_register.csv"

with ledger_path.open(encoding="utf-8-sig", newline="") as f:
    ledger = list(csv.DictReader(f))

def load(path):
    with path.open(encoding="utf-8-sig") as f:
        return {
            r["id"]: r
            for line in f if line.strip()
            for r in [json.loads(line)]
        }

original = load(original_path)
provisional = load(provisional_path)

assert len(original) == 750 and len(provisional) == 750
assert set(original) == set(provisional)

register = []

# 289 accepted product_type corrections
pt = [
    r for r in ledger
    if r["entity_field"] == "product_type"
    and r["proposed_value"] == ""
    and r["record_id"] != "ENT01751"
]
assert len(pt) == 289

for r in pt:
    rid = r["record_id"]
    assert original[rid]["entities"]["product_type"] == r["current_value"]
    assert provisional[rid]["entities"]["product_type"] == ""
    register.append({
        "record_id": rid, "entity_field": "product_type",
        "original_value": r["current_value"], "final_value": "",
        "decision": "Accept correction", "status": "Applied",
        "reason": "Manual source review: product_type not explicitly established."
    })

# 5 accepted product-name corrections
products = [r for r in ledger if r["entity_field"] == "product"]
assert len(products) == 5

for r in products:
    rid = r["record_id"]
    assert original[rid]["entities"]["product"] == r["current_value"]
    assert provisional[rid]["entities"]["product"] == r["proposed_value"]
    assert r["proposed_value"] in original[rid]["text"]
    register.append({
        "record_id": rid, "entity_field": "product",
        "original_value": r["current_value"], "final_value": r["proposed_value"],
        "decision": "Accept correction", "status": "Applied",
        "reason": "Complete product name explicitly appears in source."
    })

# 4 additional source-confirmed corrections
extras = [
    ("ENT00323", "state_tracking_number", "", "MN-90412"),
    ("ENT00323", "product", "Fleet Tracker", "Commercial Fleet Tracker"),
    ("ENT03265", "product", "Peachtree Prime", "Peachtree Prime Medicare Advantage"),
    ("ENT04930", "filing_type", "", "Informational Filing"),
]

for rid, field, old, new in extras:
    assert original[rid]["entities"][field] == old
    assert provisional[rid]["entities"][field] == new
    assert new in original[rid]["text"]
    register.append({
        "record_id": rid, "entity_field": field,
        "original_value": old, "final_value": new,
        "decision": "Accept correction", "status": "Applied",
        "reason": "Explicit source evidence; individually adjudicated."
    })

# ENT01527: reject proposed blanking, retain date
rid = "ENT01527"
assert original[rid]["entities"]["disposition_date"] == "2024-08-05"
assert provisional[rid]["entities"]["disposition_date"] == "2024-08-05"
register.append({
    "record_id": rid, "entity_field": "disposition_date",
    "original_value": "2024-08-05", "final_value": "2024-08-05",
    "decision": "Reject proposed correction; retain current value",
    "status": "Resolved - retained",
    "reason": "Source explicitly says approval was received on August 5, 2024."
})

# ENT01751: conflict unresolved; no change
rid = "ENT01751"
assert original[rid]["entities"]["product_type"] == "Commercial"
assert provisional[rid]["entities"]["product_type"] == "Commercial"
register.append({
    "record_id": rid, "entity_field": "product_type",
    "original_value": "Commercial", "final_value": "Commercial",
    "decision": "No change; unresolved",
    "status": "Unresolved",
    "reason": "Personal plan wording conflicts with Group Health / Small Group TOI evidence."
})

assert len(register) == 300
assert sum(r["status"] == "Applied" for r in register) == 298
assert sum(r["status"] == "Resolved - retained" for r in register) == 1
assert sum(r["status"] == "Unresolved" for r in register) == 1

fields = [
    "record_id", "entity_field", "original_value", "final_value",
    "decision", "status", "reason"
]

with output_path.open("w", encoding="utf-8-sig", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(register)

# Verify actual differences between original and provisional
differences = []
for rid in original:
    for field, old_value in original[rid]["entities"].items():
        new_value = provisional[rid]["entities"][field]
        if old_value != new_value:
            differences.append((rid, field))

assert len(differences) == 298, f"Expected 298 actual field changes, got {len(differences)}"

with output_path.open(encoding="utf-8-sig", newline="") as f:
    checked = list(csv.DictReader(f))

assert len(checked) == 300

print("REGISTER ROWS:", len(checked))
print("APPLIED CORRECTIONS:", sum(r["status"] == "Applied" for r in checked))
print("RESOLVED - RETAINED:", sum(r["status"] == "Resolved - retained" for r in checked))
print("UNRESOLVED:", sum(r["status"] == "Unresolved" for r in checked))
print("ACTUAL FIELD CHANGES IN PROVISIONAL:", len(differences))
print("ORIGINAL TEST RECORDS:", len(original))
print("OUTPUT:", output_path)
print("RESULT: PASS")
