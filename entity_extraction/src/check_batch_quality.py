import json
import re
from pathlib import Path
from datetime import date, datetime

DATA = Path("entity_extraction/data/raw/entity_batch_067.jsonl")
KEYS = {
    "jurisdiction",
    "product",
    "product_type",
    "carrier",
    "filing_id",
    "filing_type",
    "filing_status",
    "toi_code",
    "sub_toi_code",
    "submission_date",
    "requested_effective_date",
    "disposition_date",
    "state_tracking_number"
}
DATE_FIELDS = {
    "submission_date", "requested_effective_date", "disposition_date"
}

VALID_STATUSES = {
    "Pending", "Approved", "Rejected", "Withdrawn"
}

def value_matches_text(key, value, text):
    if not value:
        return True

    if value.casefold() in text.casefold():
        return True

    if key in DATE_FIELDS:
        try:
            parsed = datetime.strptime(value, "%Y-%m-%d").date()
            formats = [
                f"{parsed.strftime('%B')} {parsed.day}, {parsed.year}",
                f"{parsed.strftime('%b')} {parsed.day}, {parsed.year}",
                value
            ]
            return any(item.casefold() in text.casefold() for item in formats)
        except ValueError:
            return False

    return False

errors = []
warnings = []
count = 0

with DATA.open("r", encoding="utf-8-sig") as f:
    for line_no, line in enumerate(f, 1):
        if not line.strip():
            continue

        count += 1

        try:
            record = json.loads(line)
        except json.JSONDecodeError as exc:
            errors.append(f"Line {line_no}: Invalid JSON - {exc}")
            continue

        record_id = record.get("id", f"Line {line_no}")
        text = record.get("text", "")
        entities = record.get("entities", {})

        if set(entities) != KEYS:
            errors.append(f"{record_id}: Incorrect entity keys")

        for key, value in entities.items():
            if not isinstance(value, str):
                errors.append(f"{record_id}: {key} is not a string")
                continue

            if not value_matches_text(key, value, text):
                warnings.append(
                    f"{record_id}: Review {key}='{value}' against input"
                )

        for field in DATE_FIELDS:
            value = entities.get(field, "")
            if value:
                if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
                    errors.append(f"{record_id}: Invalid date format in {field}")
                else:
                    try:
                        date.fromisoformat(value)
                    except ValueError:
                        errors.append(f"{record_id}: Invalid calendar date in {field}")

        status = entities.get("filing_status", "")
        if status and status not in VALID_STATUSES:
            warnings.append(
                f"{record_id}: Review unfamiliar filing status '{status}'"
            )

batch_number = re.search(r"batch_(\d+)", DATA.stem, re.IGNORECASE).group(1)
print(f"\n--- BATCH {batch_number} ANNOTATION QUALITY REPORT ---")
print("Records checked:", count)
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

print("Note: Passing automated checks does not prove semantic correctness.")



























