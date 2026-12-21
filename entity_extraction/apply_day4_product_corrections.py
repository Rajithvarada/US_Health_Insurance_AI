import csv, json, copy, os
from pathlib import Path

original_path = Path("data/splits/test.jsonl")
provisional_path = Path("data/audit/day4_ground_truth_test_provisional.jsonl")
ledger_path = Path("data/audit/day4_correction_candidates.csv")
temp_path = provisional_path.with_suffix(".tmp")

def load(path):
    with open(path, encoding="utf-8-sig") as f:
        return [json.loads(line) for line in f if line.strip()]

with open(ledger_path, encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))

candidates = [r for r in rows if r["entity_field"] == "product"]
assert len(candidates) == 5

original = load(original_path)
baseline = load(provisional_path)

assert len(original) == 750
assert len(baseline) == 750

original_by_id = {r["id"]: r for r in original}
baseline_by_id = {r["id"]: r for r in baseline}

assert len(original_by_id) == 750
assert len(baseline_by_id) == 750
assert set(original_by_id) == set(baseline_by_id)

updated = copy.deepcopy(baseline)
updated_by_id = {r["id"]: r for r in updated}
targets = {}

# Verify all 5 candidates before applying
for row in candidates:
    rid = row["record_id"]
    old = row["current_value"]
    new = row["proposed_value"]

    assert rid in original_by_id and rid in baseline_by_id
    assert original_by_id[rid]["entities"]["product"] == old
    assert baseline_by_id[rid]["entities"]["product"] == old
    assert new in original_by_id[rid]["text"]

    targets[rid] = new
    updated_by_id[rid]["entities"]["product"] = new

# Validate only product changed; all prior provisional corrections remain
for rid, base_record in baseline_by_id.items():
    new_record = updated_by_id[rid]

    assert new_record["text"] == base_record["text"]
    assert new_record["text"] == original_by_id[rid]["text"]
    assert set(new_record["entities"]) == set(base_record["entities"])

    for field in base_record["entities"]:
        if field == "product" and rid in targets:
            assert new_record["entities"][field] == targets[rid]
        else:
            assert new_record["entities"][field] == base_record["entities"][field], (
                f"Unexpected change: {rid}, {field}"
            )

# Confirm the 289 prior product_type corrections remain applied
product_type_targets = [
    r for r in rows
    if r["entity_field"] == "product_type"
    and r["proposed_value"] == ""
    and r["record_id"] != "ENT01751"
]
assert len(product_type_targets) == 289

for row in product_type_targets:
    assert updated_by_id[row["record_id"]]["entities"]["product_type"] == ""

# ENT01751 remains unchanged from original
assert updated_by_id["ENT01751"] == original_by_id["ENT01751"]

# Write temporary output and reload for verification
with open(temp_path, "w", encoding="utf-8", newline="\n") as f:
    for record in updated:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")

checked = load(temp_path)
checked_by_id = {r["id"]: r for r in checked}

assert len(checked) == 750
assert len(checked_by_id) == 750
assert set(checked_by_id) == set(original_by_id)

for rid, expected_record in updated_by_id.items():
    assert checked_by_id[rid] == expected_record

# Replace provisional copy only after every check passes
os.replace(temp_path, provisional_path)

print("PRODUCT CORRECTIONS APPLIED:", len(targets))
print("PRODUCT_TYPE CORRECTIONS PRESERVED:", len(product_type_targets))
print("PROVISIONAL RECORDS:", len(checked))
print("UNIQUE IDS:", len(checked_by_id))
print("SOURCE TEXT CHANGES: 0")
print("OTHER ENTITY CHANGES IN THIS STEP: 0")
print("ENT01751: UNCHANGED")
print("ORIGINAL test.jsonl: UNMODIFIED")
print("RESULT: PASS")
