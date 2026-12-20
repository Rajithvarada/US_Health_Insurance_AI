
import json
import sys
from pathlib import Path
from collections import Counter

DEFAULT_PATH = Path(
    "entity_extraction/data/raw/entity_extraction_pilot.jsonl"
)

path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_PATH

if not path.exists():
    print("ERROR: File not found:", path)
    sys.exit(1)

records = []

with path.open("r", encoding="utf-8") as file:
    for line_number, line in enumerate(file, start=1):
        if not line.strip():
            continue

        try:
            records.append(json.loads(line))
        except json.JSONDecodeError as error:
            print(f"ERROR: Invalid JSON at line {line_number}: {error}")
            sys.exit(1)

if not records:
    print("ERROR: No records found.")
    sys.exit(1)

counts = Counter()

for record in records:
    entities = record.get("entities", {})

    for entity, value in entities.items():
        if isinstance(value, str) and value.strip():
            counts[entity] += 1

print("\n--- ENTITY DISTRIBUTION REPORT ---")
print("File:", path)
print("Total records:", len(records))
print("\nEntity                  Populated   Absent")

for entity in records[0]["entities"]:
    populated = counts[entity]
    absent = len(records) - populated
    print(f"{entity:<25}{populated:<12}{absent}")

print("\nTotal populated entity values:", sum(counts.values()))
