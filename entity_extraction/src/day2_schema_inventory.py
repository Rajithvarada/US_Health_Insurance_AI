import json
import csv
from pathlib import Path
from collections import Counter, defaultdict

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "processed" / "entity_dataset_combined_raw_5000.jsonl"
DOCS = ROOT / "docs"

DOCS.mkdir(exist_ok=True)

OLD_KEYS = {
    "jurisdiction", "product", "product_type", "company_name",
    "filing_id", "filing_type", "filing_status", "toi", "sub_toi",
    "submission_date", "requested_effective_date",
    "disposition_date", "state_tracking_number"
}

NEW_KEYS = {
    "carrier", "jurisdiction", "product", "product_type",
    "filing_id", "state_tracking_number", "filing_type",
    "filing_status", "submission_date", "requested_effective_date",
    "disposition_date", "toi_code", "sub_toi_code"
}

DATE_FIELDS = {
    "submission_date",
    "requested_effective_date",
    "disposition_date"
}

records = []
invalid_json = []

with RAW.open("r", encoding="utf-8-sig") as f:
    for line_no, line in enumerate(f, 1):
        if not line.strip():
            continue
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError as e:
            invalid_json.append((line_no, str(e)))

schema_counts = Counter()
field_empty = Counter()
field_nonempty = Counter()
field_values = defaultdict(Counter)
status_by_schema = defaultdict(Counter)
date_invalid = Counter()
span_entity_types = Counter()
span_examples = []

for record in records:
    entities = record.get("entities")

    if isinstance(entities, dict):
        keys = set(entities.keys())

        if keys == OLD_KEYS:
            schema = "OLD"
        elif keys == NEW_KEYS:
            schema = "NEW"
        else:
            schema = "UNKNOWN"

        schema_counts[schema] += 1

        for field, value in entities.items():
            if value == "":
                field_empty[(schema, field)] += 1
            else:
                field_nonempty[(schema, field)] += 1
                field_values[(schema, field)][str(value)] += 1

            if field == "filing_status" and value:
                status_by_schema[schema][str(value)] += 1

            if field in DATE_FIELDS and value:
                import re
                if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(value)):
                    date_invalid[(schema, field)] += 1

    elif isinstance(entities, list):
        schema_counts["SPAN_LIST"] += 1

        for item in entities:
            if isinstance(item, dict):
                entity_type = item.get("label", item.get("type", "UNKNOWN"))
                span_entity_types[str(entity_type)] += 1

        if len(span_examples) < 5:
            span_examples.append({
                "id": record.get("id"),
                "top_level_keys": sorted(record.keys()),
                "entities_sample": entities[:3]
            })
    else:
        schema_counts["UNKNOWN"] += 1

report = []

report.append("DAY 2 - SCHEMA INVENTORY REPORT")
report.append("=" * 60)
report.append(f"Source: {RAW}")
report.append(f"Total records: {len(records)}")
report.append(f"Invalid JSON lines: {len(invalid_json)}")
report.append("")
report.append("SCHEMA DISTRIBUTION")
report.append("-" * 40)

for schema, count in schema_counts.items():
    report.append(f"{schema}: {count}")

report.append("")
report.append("EMPTY AND NON-EMPTY FIELD COUNTS")
report.append("-" * 40)

for schema in ("OLD", "NEW"):
    report.append(f"\n[{schema} SCHEMA]")
    fields = OLD_KEYS if schema == "OLD" else NEW_KEYS

    for field in sorted(fields):
        report.append(
            f"{field}: empty={field_empty[(schema, field)]}, "
            f"non_empty={field_nonempty[(schema, field)]}"
        )

report.append("")
report.append("FILING STATUS DISTRIBUTION")
report.append("-" * 40)

for schema in ("OLD", "NEW"):
    report.append(f"\n[{schema}]")
    for value, count in status_by_schema[schema].most_common():
        report.append(f"{value}: {count}")

report.append("")
report.append("DATE FORMAT ISSUES")
report.append("-" * 40)

if date_invalid:
    for (schema, field), count in sorted(date_invalid.items()):
        report.append(f"{schema}.{field}: {count}")
else:
    report.append("No date-format issues detected.")

report.append("")
report.append("SPAN-LIST ENTITY TYPES")
report.append("-" * 40)

for entity_type, count in span_entity_types.most_common():
    report.append(f"{entity_type}: {count}")

report.append("")
report.append("INVALID JSON DETAILS")
report.append("-" * 40)

for line_no, error in invalid_json:
    report.append(f"Line {line_no}: {error}")

report_path = DOCS / "day2_schema_inventory_report.txt"
report_path.write_text("\n".join(report), encoding="utf-8")

csv_path = DOCS / "day2_schema_field_summary.csv"

with csv_path.open("w", newline="", encoding="utf-8-sig") as f:
    writer = csv.writer(f)
    writer.writerow([
        "schema", "field", "empty_count", "non_empty_count",
        "distinct_nonempty_values"
    ])

    for schema, fields in (("OLD", OLD_KEYS), ("NEW", NEW_KEYS)):
        for field in sorted(fields):
            writer.writerow([
                schema,
                field,
                field_empty[(schema, field)],
                field_nonempty[(schema, field)],
                len(field_values[(schema, field)])
            ])

span_path = DOCS / "day2_span_list_samples.json"

span_path.write_text(
    json.dumps(span_examples, indent=2, ensure_ascii=False),
    encoding="utf-8"
)

print("\nDAY 2 SCHEMA INVENTORY COMPLETED")
print("=" * 45)
print(f"Total records: {len(records)}")
print(f"Invalid JSON: {len(invalid_json)}")
print(f"Schema counts: {dict(schema_counts)}")
print(f"Report: {report_path}")
print(f"CSV: {csv_path}")
print(f"Span samples: {span_path}")
print("\nOriginal raw dataset was not modified.")