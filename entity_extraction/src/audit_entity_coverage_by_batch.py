
import json
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"

OLD_FIELDS = [
    "jurisdiction", "product", "product_type", "company_name",
    "filing_id", "filing_type", "filing_status", "toi", "sub_toi",
    "submission_date", "requested_effective_date",
    "disposition_date", "state_tracking_number"
]

NEW_FIELDS = [
    "carrier", "jurisdiction", "product", "product_type",
    "filing_id", "state_tracking_number", "filing_type",
    "filing_status", "submission_date", "requested_effective_date",
    "disposition_date", "toi_code", "sub_toi_code"
]

totals = Counter()
field_totals = Counter()
batch_results = []
errors = []

files = sorted(
    f for f in RAW_DIR.glob("entity_batch_*.jsonl")
    if len(f.stem) == len("entity_batch_001")
    and f.stem[-3:].isdigit()
)

for file_path in files:
    batch = Counter()
    field_counts = Counter()

    with file_path.open("r", encoding="utf-8-sig") as file:
        for line_number, line in enumerate(file, start=1):
            if not line.strip():
                continue

            try:
                record = json.loads(line)
                entities = record.get("entities")

                if isinstance(entities, list):
                    batch["SPAN_LIST"] += 1
                    continue

                if not isinstance(entities, dict):
                    batch["INVALID"] += 1
                    errors.append(
                        f"{file_path.name}:{line_number} invalid entities type"
                    )
                    continue

                keys = set(entities.keys())

                if "company_name" in keys:
                    schema = "OLD"
                    expected_fields = OLD_FIELDS
                elif "carrier" in keys:
                    schema = "NEW"
                    expected_fields = NEW_FIELDS
                else:
                    batch["INVALID"] += 1
                    errors.append(
                        f"{file_path.name}:{line_number} unknown schema"
                    )
                    continue

                batch[schema] += 1

                for field in expected_fields:
                    value = entities.get(field, "")
                    if isinstance(value, str) and value.strip():
                        field_counts[field + "|" + schema] += 1
                    elif value == "":
                        field_counts[field + "|" + schema] += 0
                    else:
                        errors.append(
                            f"{file_path.name}:{line_number} "
                            f"{field}: non-string value"
                        )

            except Exception as error:
                batch["INVALID"] += 1
                errors.append(
                    f"{file_path.name}:{line_number} {error}"
                )

    total = sum(batch.values())
    batch_results.append((file_path.name, batch, total, field_counts))
    totals.update(batch)

print("\n===== BATCH SCHEMA DISTRIBUTION =====")
print(f"{'BATCH':<20}{'OLD':>7}{'NEW':>7}{'SPAN':>8}{'INVALID':>10}{'TOTAL':>8}")

for name, counts, total, _ in batch_results:
    print(
        f"{name:<20}{counts['OLD']:>7}{counts['NEW']:>7}"
        f"{counts['SPAN_LIST']:>8}{counts['INVALID']:>10}{total:>8}"
    )

print("\n===== GRAND TOTAL =====")
for key in ["OLD", "NEW", "SPAN_LIST", "INVALID"]:
    print(f"{key:<15}: {totals[key]}")
print(f"{'TOTAL':<15}: {sum(totals.values())}")

print("\n===== FIELD COVERAGE BY SCHEMA =====")

for schema, fields in [("OLD", OLD_FIELDS), ("NEW", NEW_FIELDS)]:
    schema_total = totals[schema]
    print(f"\n--- {schema} ({schema_total} records) ---")
    print(f"{'FIELD':<30}{'POPULATED':>12}{'EMPTY':>10}")

    for field in fields:
        populated = sum(
            counts[field + "|" + schema]
            for _, _, _, counts in batch_results
        )
        empty = schema_total - populated
        print(f"{field:<30}{populated:>12}{empty:>10}")

print("\n===== ERROR SUMMARY =====")
print("Errors:", len(errors))
for error in errors[:30]:
    print(error)

if len(errors) > 30:
    print(f"... and {len(errors) - 30} more errors")

print("\nAudit completed. Source JSONL files were not modified.")
