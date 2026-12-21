
import json
import re
from pathlib import Path

DATA_FILE = Path("entity_extraction/data/raw/entity_batch_033.jsonl")
CORRECTIONS_FILE = Path("entity_extraction/data/raw/batch_033_corrections.txt")

allowed_values = {"Personal", "Commercial", ""}

corrections = {}

with CORRECTIONS_FILE.open("r", encoding="utf-8") as file:
    for line in file:
        line = line.strip()
        match = re.fullmatch(r'(ENT\d+):\s*"([^"]*)"', line)

        if match:
            record_id, value = match.groups()

            if value not in allowed_values:
                raise ValueError(f"Invalid value: {record_id}: {value}")

            corrections[record_id] = value

records = []
with DATA_FILE.open("r", encoding="utf-8") as file:
    for line in file:
        if line.strip():
            records.append(json.loads(line))

data_ids = {record["id"] for record in records}

if len(records) != 75 or len(data_ids) != 75:
    raise ValueError("Expected 75 unique JSONL records.")

if len(corrections) != 75 or set(corrections) != data_ids:
    raise ValueError("Correction IDs do not exactly match dataset IDs.")

for record in records:
    record["entities"]["product_type"] = corrections[record["id"]]

with DATA_FILE.open("w", encoding="utf-8") as file:
    for record in records:
        file.write(json.dumps(record, ensure_ascii=False) + "\n")

print("BATCH 033 PRODUCT_TYPE UPDATE SUCCESSFUL")
print("Records updated:", len(records))
print("Correction IDs verified:", len(corrections))
