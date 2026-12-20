
import json
import sys
from pathlib import Path
from collections import Counter

DEFAULT_PATH = Path("entity_extraction/data/raw/entity_batch_067.jsonl")
path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_PATH

OLD_SCHEMA = {
    "jurisdiction", "product", "product_type", "company_name",
    "filing_id", "filing_type", "filing_status", "toi", "sub_toi",
    "submission_date", "requested_effective_date", "disposition_date",
    "state_tracking_number"
}

NEW_SCHEMA = {
    "carrier", "jurisdiction", "product", "product_type",
    "filing_id", "state_tracking_number", "filing_type",
    "filing_status", "submission_date", "requested_effective_date",
    "disposition_date", "toi_code", "sub_toi_code"
}

records = []
errors = []
schema_counts = Counter()

if not path.exists():
    print("ERROR: File not found:", path)
    sys.exit(1)

with path.open("r", encoding="utf-8-sig") as file:
    for line_number, line in enumerate(file, 1):
        if not line.strip():
            errors.append(f"Line {line_number}: Empty line")
            continue

        try:
            record = json.loads(line)
        except json.JSONDecodeError as error:
            errors.append(f"Line {line_number}: Invalid JSON - {error}")
            continue

        if not isinstance(record, dict):
            errors.append(f"Line {line_number}: Record must be a JSON object")
            continue

        records.append(record)

        record_id = record.get("id")
        if not isinstance(record_id, str) or not record_id.strip():
            errors.append(f"Line {line_number}: Missing or invalid ID")

        text = record.get("text")
        if not isinstance(text, str) or not text.strip():
            errors.append(f"Line {line_number}: Empty or invalid input text")

        entities = record.get("entities")
        if not isinstance(entities, dict):
            errors.append(f"Line {line_number}: Entities must be an object")
            continue

        keys = set(entities)

        if keys == OLD_SCHEMA:
            schema_counts["OLD"] += 1
        elif keys == NEW_SCHEMA:
            schema_counts["NEW"] += 1
        else:
            errors.append(f"Line {line_number}: Unknown or incorrect entity schema")

        for key, value in entities.items():
            if not isinstance(value, str):
                errors.append(f"Line {line_number}: {key} must be a string")

ids = [
    record["id"] for record in records
    if isinstance(record.get("id"), str) and record["id"].strip()
]
duplicate_ids = [
    item for item, count in Counter(ids).items() if count > 1
]

print("\n===== DATASET VALIDATION REPORT =====")
print("File:", path)
print("Total records:", len(records))
print("Unique valid IDs:", len(set(ids)))
print("Duplicate IDs:", duplicate_ids)
print("OLD schema records:", schema_counts["OLD"])
print("NEW schema records:", schema_counts["NEW"])
print("Validation errors:", len(errors))

for error in errors:
    print("ERROR:", error)

if records and not errors and not duplicate_ids:
    print("\nRESULT: STRUCTURAL VALIDATION PASSED")
else:
    print("\nRESULT: VALIDATION FAILED - REVIEW ERRORS")
