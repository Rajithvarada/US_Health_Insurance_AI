import json
from pathlib import Path

path = Path("entity_extraction/data/raw/entity_extraction_pilot.jsonl")

updates = {
    "ENT0008": "The workers compensation insurance rate filing in Nevada was rejected on 2026-03-15.",
    "ENT0017": "Cedar Insurance's renters insurance rate filing was approved in Michigan on 2026-05-12."
}

records = []

with path.open("r", encoding="utf-8") as file:
    for line in file:
        if not line.strip():
            continue

        record = json.loads(line)

        if record["id"] in updates:
            record["text"] = updates[record["id"]]

        records.append(record)

with path.open("w", encoding="utf-8") as file:
    for record in records:
        file.write(json.dumps(record, ensure_ascii=False) + "\n")

print("Updated records:", len(updates))
print("Total records:", len(records))
