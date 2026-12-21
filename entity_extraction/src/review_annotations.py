import json
from pathlib import Path

path = Path("entity_extraction/data/raw/entity_extraction_pilot.jsonl")

with path.open("r", encoding="utf-8") as file:
    records = [json.loads(line) for line in file if line.strip()]

for record in records:
    print("\n" + "=" * 75)
    print("ID:", record["id"])
    print("INPUT:", record["text"])
    print("ANNOTATED ENTITIES:")

    populated = {
        key: value
        for key, value in record["entities"].items()
        if value.strip()
    }

    if populated:
        for key, value in populated.items():
            print(f"  {key}: {value}")
    else:
        print("  No entities found")

print("\nTotal records displayed:", len(records))
