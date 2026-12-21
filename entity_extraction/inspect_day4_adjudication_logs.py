import csv
from pathlib import Path

for filename in [
    "data/audit/day4_correction_candidates.csv",
    "data/audit/day4_exception_log.csv"
]:
    path = Path(filename)
    print("\nFILE:", filename)

    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        print("COLUMNS:", reader.fieldnames)
        rows = list(reader)
        print("TOTAL ROWS:", len(rows))

        for row in rows:
            if row.get("record_id") == "ENT01527" or row.get("record_id") in {
                "ENT00323", "ENT03265", "ENT04930"
            }:
                print(row)

print("\nINSPECTION ONLY - NO FILES MODIFIED")
