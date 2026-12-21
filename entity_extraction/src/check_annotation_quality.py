
import json
import re
import sys
from pathlib import Path
from datetime import date

DEFAULT_DATA = Path("entity_extraction/data/raw/entity_batch_067.jsonl")
DATA = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_DATA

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

DATE_FIELDS = {
    "submission_date", "requested_effective_date", "disposition_date"
}

VALID_STATUSES = {
    "Pending", "Approved", "Rejected", "Withdrawn"
}

errors = []
warnings = []
count = 0
schema_counts = {"OLD": 0, "NEW": 0}

if not DATA.exists():
    print("ERROR: File not found:", DATA)
    sys.exit(1)

with DATA.open("r", encoding="utf-8-sig") as file:
    for line_no, line in enumerate(file, 1):
        if not line.strip():
            errors.append(f"Line {line_no}: Empty line")
            continue

        try:
            record = json.loads(line)
        except json.JSONDecodeError as error:
            errors.append(f"Line {line_no}: Invalid JSON - {error}")
            continue

        count += 1

        if not isinstance(record, dict):
            errors.append(f"Line {line_no}: Record must be an object")
            continue

        text = record.get("text", "")
        entities = record.get("entities", {})

        if not isinstance(text, str):
            errors.append(f"Line {line_no}: Text must be a string")
            continue

        if not isinstance(entities, dict):
            errors.append(f"Line {line_no}: Entities must be an object")
            continue

        keys = set(entities)

        if keys == OLD_SCHEMA:
            schema_counts["OLD"] += 1
        elif keys == NEW_SCHEMA:
            schema_counts["NEW"] += 1
        else:
            errors.append(f"Line {line_no}: Unknown or incorrect entity schema")
            continue

        for key, value in entities.items():
            if not isinstance(value, str):
                errors.append(f"Line {line_no}: {key} is not a string")
                continue

            if value and value.casefold() not in text.casefold():
                if key not in DATE_FIELDS:
                    warnings.append(
                        f"Line {line_no}: Review {key}='{value}' against input"
                    )

        for field in DATE_FIELDS:
            value = entities.get(field, "")
            if value:
                if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
                    errors.append(
                        f"Line {line_no}: Invalid date format in {field}"
                    )
                else:
                    try:
                        date.fromisoformat(value)
                    except ValueError:
                        errors.append(
                            f"Line {line_no}: Invalid calendar date in {field}"
                        )

        status = entities.get("filing_status", "")
        if status and status not in VALID_STATUSES:
            warnings.append(
                f"Line {line_no}: Review unfamiliar filing status '{status}'"
            )

print("\n===== ANNOTATION QUALITY REPORT =====")
print("File:", DATA)
print("Records checked:", count)
print("OLD schema records:", schema_counts["OLD"])
print("NEW schema records:", schema_counts["NEW"])
print("Errors:", len(errors))
print("Warnings for manual review:", len(warnings))

for item in errors:
    print("ERROR:", item)

for item in warnings:
    print("REVIEW:", item)

if not errors:
    print("\nRESULT: AUTOMATED CHECKS PASSED")
else:
    print("\nRESULT: CORRECTIONS REQUIRED")

print("Note: Automated checks do not prove semantic correctness.")
