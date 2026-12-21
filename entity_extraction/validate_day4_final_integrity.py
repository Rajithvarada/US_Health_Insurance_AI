import json
import csv
from pathlib import Path
from collections import Counter

original_path = Path("data/splits/test.jsonl")
provisional_path = Path("data/audit/day4_ground_truth_test_provisional.jsonl")
register_path = Path("data/audit/day4_final_adjudication_register.csv")

EXPECTED_FIELDS = {
    "carrier", "disposition_date", "filing_id", "filing_status",
    "filing_type", "jurisdiction", "product", "product_type",
    "requested_effective_date", "state_tracking_number",
    "sub_toi_code", "submission_date", "toi_code"
}

def load_jsonl(path):
    with path.open(encoding="utf-8-sig") as f:
        return [json.loads(line) for line in f if line.strip()]

original = load_jsonl(original_path)
provisional = load_jsonl(provisional_path)

assert len(original) == 750
assert len(provisional) == 750

old = {r["id"]: r for r in original}
new = {r["id"]: r for r in provisional}

assert len(old) == 750
assert len(new) == 750
assert set(old) == set(new)

# Verify schema, source text and collect actual field changes
actual_changes = []
all_empty_ids = []

for rid in old:
    a = old[rid]
    b = new[rid]

    assert set(a.keys()) == {"id", "text", "entities"}
    assert set(b.keys()) == {"id", "text", "entities"}
    assert a["text"] == b["text"]
    assert set(a["entities"]) == EXPECTED_FIELDS
    assert set(b["entities"]) == EXPECTED_FIELDS

    if all(value == "" for value in b["entities"].values()):
        all_empty_ids.append(rid)

    for field in EXPECTED_FIELDS:
        if a["entities"][field] != b["entities"][field]:
            actual_changes.append((rid, field))

# Verify adjudication register
with register_path.open(encoding="utf-8-sig", newline="") as f:
    register = list(csv.DictReader(f))

assert len(register) == 300

pair_counts = Counter((r["record_id"], r["entity_field"]) for r in register)
assert all(count == 1 for count in pair_counts.values()), "Duplicate register pairs"

applied = [r for r in register if r["status"] == "Applied"]
retained = [r for r in register if r["status"] == "Resolved - retained"]
unresolved = [r for r in register if r["status"] == "Unresolved"]

assert len(applied) == 298
assert len(retained) == 1
assert len(unresolved) == 1

authorized_changes = set()

for row in applied:
    rid = row["record_id"]
    field = row["entity_field"]
    assert rid in old
    assert field in EXPECTED_FIELDS
    assert old[rid]["entities"][field] == row["original_value"]
    assert new[rid]["entities"][field] == row["final_value"]
    authorized_changes.add((rid, field))

assert len(authorized_changes) == 298
assert set(actual_changes) == authorized_changes, "Unauthorized or missing changes"

# Verify retained and unresolved records
assert new["ENT01527"]["entities"]["disposition_date"] == "2024-08-05"
assert new["ENT01751"]["entities"]["product_type"] == "Commercial"

assert len(all_empty_ids) == 37, (
    f"Expected 37 all-empty records, found {len(all_empty_ids)}"
)

print("ORIGINAL RECORDS:", len(original))
print("PROVISIONAL RECORDS:", len(provisional))
print("UNIQUE IDS:", len(new))
print("SCHEMA VALIDATION: 750/750 PASS")
print("SOURCE TEXT PRESERVATION: 750/750 PASS")
print("ALL-EMPTY RECORDS:", len(all_empty_ids))
print("REGISTER DECISIONS:", len(register))
print("APPLIED CORRECTIONS:", len(applied))
print("RESOLVED RETAINED:", len(retained))
print("UNRESOLVED:", len(unresolved))
print("AUTHORIZED FIELD CHANGES:", len(actual_changes))
print("UNAUTHORIZED CHANGES: 0")
print("ENT01527: RETAINED")
print("ENT01751: UNRESOLVED, UNCHANGED")
print("RESULT: PASS")
