import json, os
from pathlib import Path

original_path = Path("data/splits/test.jsonl")
provisional_path = Path("data/audit/day4_ground_truth_test_provisional.jsonl")
temp_path = provisional_path.with_suffix(".tmp")

def load(path):
    with open(path, encoding="utf-8-sig") as f:
        return [json.loads(line) for line in f if line.strip()]

original = load(original_path)
baseline = load(provisional_path)

original_by_id = {r["id"]: r for r in original}
updated = [json.loads(json.dumps(r)) for r in baseline]
updated_by_id = {r["id"]: r for r in updated}

assert len(original) == 750 and len(baseline) == 750
assert len(original_by_id) == 750 and len(updated_by_id) == 750
assert set(original_by_id) == set(updated_by_id)

corrections = [
    ("ENT00323", "state_tracking_number", "", "MN-90412"),
    ("ENT00323", "product", "Fleet Tracker", "Commercial Fleet Tracker"),
    ("ENT03265", "product", "Peachtree Prime", "Peachtree Prime Medicare Advantage"),
    ("ENT04930", "filing_type", "", "Informational Filing"),
]

for rid, field, old, new in corrections:
    source = original_by_id[rid]
    current = updated_by_id[rid]

    assert source["entities"][field] == old, f"Original mismatch: {rid} {field}"
    assert current["entities"][field] == old, f"Provisional mismatch: {rid} {field}"
    assert new in source["text"], f"Proposed value not found in source: {rid} {field}"

    current["entities"][field] = new

# Verify all other data remains identical to the prior provisional copy
for rid, old_record in {r["id"]: r for r in baseline}.items():
    new_record = updated_by_id[rid]
    assert new_record["text"] == old_record["text"]

    for field, old_value in old_record["entities"].items():
        expected = old_value
        for crid, cfield, before, after in corrections:
            if crid == rid and cfield == field:
                expected = after
        assert new_record["entities"][field] == expected, (
            f"Unexpected change: {rid} {field}"
        )

# Confirm earlier 289 + 5 corrections remain present
for rid in ["ENT03535", "ENT03509", "ENT03531", "ENT03516", "ENT03524"]:
    assert updated_by_id[rid]["entities"]["product"] != original_by_id[rid]["entities"]["product"]

for rid in [
    "ENT03268", "ENT03053", "ENT03937", "ENT04008", "ENT04520",
    "ENT02690", "ENT03965", "ENT02814", "ENT05026"
]:
    # Earlier product_type correction check; exact 289 are verified in the next full audit.
    assert updated_by_id[rid]["entities"]["product_type"] == ""

# ENT01527 must retain its original disposition date
assert updated_by_id["ENT01527"]["entities"]["disposition_date"] == "2024-08-05"

with open(temp_path, "w", encoding="utf-8", newline="\n") as f:
    for record in updated:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")

checked = load(temp_path)
assert len(checked) == 750
assert len({r["id"] for r in checked}) == 750

checked_by_id = {r["id"]: r for r in checked}
for rid, field, old, new in corrections:
    assert checked_by_id[rid]["entities"][field] == new

os.replace(temp_path, provisional_path)

print("ADDITIONAL CORRECTIONS APPLIED:", len(corrections))
for rid, field, old, new in corrections:
    print(rid, field, repr(old), "->", repr(new))

print("PROVISIONAL RECORDS:", len(checked))
print("UNIQUE IDS:", len(checked_by_id))
print("SOURCE TEXT CHANGES: 0")
print("ENT01527 DISPOSITION DATE: RETAINED 2024-08-05")
print("ORIGINAL test.jsonl: UNMODIFIED")
print("RESULT: PASS")
