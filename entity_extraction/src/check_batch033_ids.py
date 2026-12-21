import json
from pathlib import Path

data_file = Path("entity_extraction/data/raw/entity_batch_033.jsonl")
correction_file = Path("entity_extraction/data/raw/batch_033_corrections.txt")

data_ids = []
with data_file.open(encoding="utf-8") as f:
    for line in f:
        if line.strip():
            data_ids.append(json.loads(line)["id"])

correction_ids = []
with correction_file.open(encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if line.startswith("* ENT"):
            record_id = line.split(":", 1)[0].replace("* ", "").strip()
            correction_ids.append(record_id)

print("JSONL record count:", len(data_ids))
print("Correction count:", len(correction_ids))
print("Unique JSONL IDs:", len(set(data_ids)))
print("Unique correction IDs:", len(set(correction_ids)))
print("Missing from JSONL:", sorted(set(correction_ids) - set(data_ids)))
print("Missing from corrections:", sorted(set(data_ids) - set(correction_ids)))