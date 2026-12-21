import csv
import json
import copy
import os
from pathlib import Path

base = Path(".")
original_path = base / "data/splits/test.jsonl"
ledger_path = base / "data/audit/day4_correction_candidates.csv"
output_path = base / "data/audit/day4_ground_truth_test_provisional.jsonl"
temp_path = output_path.with_suffix(".tmp")

# 1. Read correction ledger
with ledger_path.open("r", encoding="utf-8-sig", newline="") as f:
    candidates = list(csv.DictReader(f))

selected = [
    row for row in candidates
    if row["entity_field"] == "product_type"
    and row["proposed_value"] == ""
    and row["record_id"] != "ENT01751"
]

assert len(selected) == 289, f"Expected 289 corrections, found {len(selected)}"
target_ids = [row["record_id"] for row in selected]
assert len(target_ids) == len(set(target_ids)), "Duplicate target record IDs"

# 2. Load untouched original test split
with original_path.open("r", encoding="utf-8-sig") as f:
    original = [json.loads(line) for line in f if line.strip()]

assert len(original) == 750, f"Expected 750 original records, found {len(original)}"

original_ids = [r["id"] for r in original]
assert len(original_ids) == len(set(original_ids)), "Duplicate IDs in original"

original_by_id = {r["id"]: r for r in original}
expected = copy.deepcopy(original)
expected_by_id = {r["id"]: r for r in expected}

# 3. Verify every candidate before changing anything
for row in selected:
    rid = row["record_id"]
    assert rid in original_by_id, f"Missing record: {rid}"

    source_record = original_by_id[rid]
    assert "product_type" in source_record["entities"], f"Missing field: {rid}"
    assert source_record["entities"]["product_type"] == row["current_value"], (
        f"Current value mismatch: {rid}"
    )

    expected_by_id[rid]["entities"]["product_type"] = ""

# 4. Confirm exception is excluded and remains unchanged
assert "ENT01751" not in target_ids
assert expected_by_id["ENT01751"] == original_by_id["ENT01751"]

# 5. Write to temporary file, not directly to the final output
with temp_path.open("w", encoding="utf-8", newline="\n") as f:
    for record in expected:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")

# 6. Reload and verify temporary output
with temp_path.open("r", encoding="utf-8") as f:
    checked = [json.loads(line) for line in f if line.strip()]

assert len(checked) == 750, "Output record count mismatch"
checked_by_id = {r["id"]: r for r in checked}
assert len(checked_by_id) == 750, "Output duplicate IDs"

assert set(checked_by_id) == set(original_by_id), "Record ID set changed"

for rid, old_record in original_by_id.items():
    new_record = checked_by_id[rid]

    assert new_record["text"] == old_record["text"], f"Source text changed: {rid}"

    old_entities = old_record["entities"]
    new_entities = new_record["entities"]

    assert set(new_entities) == set(old_entities), f"Entity keys changed: {rid}"

    for field in old_entities:
        if field == "product_type" and rid in target_ids:
            assert new_entities[field] == "", f"Correction failed: {rid}"
        else:
            assert new_entities[field] == old_entities[field], (
                f"Unexpected entity change: {rid}, {field}"
            )

assert checked_by_id["ENT01751"] == original_by_id["ENT01751"]

# 7. Replace provisional copy only after all checks pass
os.replace(temp_path, output_path)

print("PRODUCT_TYPE CORRECTIONS APPLIED:", len(target_ids))
print("ORIGINAL RECORDS:", len(original))
print("PROVISIONAL RECORDS:", len(checked))
print("UNIQUE IDS:", len(checked_by_id))
print("SOURCE TEXT CHANGES: 0")
print("UNRELATED ENTITY CHANGES: 0")
print("ENT01751: UNCHANGED")
print("ORIGINAL test.jsonl: UNMODIFIED")
print("OUTPUT:", output_path)
print("RESULT: PASS")
