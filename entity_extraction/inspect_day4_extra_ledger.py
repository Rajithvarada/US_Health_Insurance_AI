import csv

path = "data/audit/day4_correction_candidates.csv"

targets = {
    ("ENT00323", "state_tracking_number"),
    ("ENT00323", "product"),
    ("ENT03265", "product"),
    ("ENT04930", "filing_type"),
}

with open(path, encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))

for row in rows:
    key = (row["record_id"], row["entity_field"])
    if key in targets or row["record_id"] == "ENT01527":
        print(row)

print("\nTOTAL LEDGER ROWS:", len(rows))
print("CHECK COMPLETE - NO FILES MODIFIED")
