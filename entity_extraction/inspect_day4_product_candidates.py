import csv, json
from pathlib import Path

with open("data/audit/day4_correction_candidates.csv", encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))

candidates = [r for r in rows if r["entity_field"] == "product"]

assert len(candidates) == 5, f"Expected 5 product candidates, found {len(candidates)}"

def load(path):
    with open(path, encoding="utf-8-sig") as f:
        return {r["id"]: r for r in (json.loads(line) for line in f if line.strip())}

original = load("data/splits/test.jsonl")
provisional = load("data/audit/day4_ground_truth_test_provisional.jsonl")

print("PRODUCT CANDIDATES:", len(candidates))
print("=" * 90)

for row in candidates:
    rid = row["record_id"]
    old = row["current_value"]
    new = row["proposed_value"]

    assert rid in original and rid in provisional, f"Missing ID: {rid}"
    assert original[rid]["entities"]["product"] == old, f"Original mismatch: {rid}"
    assert provisional[rid]["entities"]["product"] == old, f"Provisional mismatch: {rid}"
    assert new in original[rid]["text"], f"Proposed product not found in source: {rid}"

    print("ID:", rid)
    print("CURRENT:", repr(old))
    print("PROPOSED:", repr(new))
    print("SOURCE:", original[rid]["text"])
    print("-" * 90)

print("RESULT: PASS - all 5 candidates match original and provisional values; proposed names occur in source.")
