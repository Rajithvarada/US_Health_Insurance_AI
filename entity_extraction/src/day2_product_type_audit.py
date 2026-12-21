import json
import csv
from pathlib import Path
from collections import Counter, defaultdict

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "processed" / "entity_dataset_combined_raw_5000.jsonl"
DOCS = ROOT / "docs"
DOCS.mkdir(exist_ok=True)

type_counts = defaultdict(Counter)
product_counts = defaultdict(Counter)
combinations = defaultdict(Counter)
empty_counts = Counter()
invalid_types = []
records = Counter()
examples = defaultdict(list)

with RAW.open("r", encoding="utf-8-sig") as f:
    for line_no, line in enumerate(f, 1):
        if not line.strip():
            continue

        try:
            record = json.loads(line)
        except json.JSONDecodeError as e:
            invalid_types.append((line_no, str(e)))
            continue

        entities = record.get("entities")

        if not isinstance(entities, dict):
            continue

        keys = set(entities)

        if "company_name" in keys and "sub_toi" in keys:
            schema = "OLD"
        elif "carrier" in keys and "toi_code" in keys:
            schema = "NEW"
        else:
            continue

        records[schema] += 1

        product_type = entities.get("product_type", "")
        product = entities.get("product", "")

        if not isinstance(product_type, str):
            invalid_types.append(
                (line_no, f"{record.get('id')}: product_type is not string")
            )
            continue

        if not isinstance(product, str):
            invalid_types.append(
                (line_no, f"{record.get('id')}: product is not string")
            )
            continue

        if not product_type:
            empty_counts[schema] += 1
        else:
            type_counts[schema][product_type] += 1

            if len(examples[(schema, product_type)]) < 5:
                examples[(schema, product_type)].append(
                    record.get("id", "UNKNOWN")
                )

        if product and product_type:
            combinations[schema][(product, product_type)] += 1

report = [
    "DAY 2 - PRODUCT TYPE CONSISTENCY AUDIT",
    "=" * 60,
    f"OLD records: {records['OLD']}",
    f"NEW records: {records['NEW']}",
    f"Invalid JSON / field records: {len(invalid_types)}",
    ""
]

for schema in ("OLD", "NEW"):
    report.extend([
        f"[{schema} SCHEMA]",
        "-" * 40,
        f"Empty product_type: {empty_counts[schema]}",
        f"Distinct product_type values: {len(type_counts[schema])}",
        ""
    ])

    for value, count in type_counts[schema].most_common():
        ids = ", ".join(examples[(schema, value)])
        report.append(
            f"{value} | count={count} | examples={ids}"
        )

    report.append("")

    report.append("MOST COMMON PRODUCT + PRODUCT_TYPE PAIRS")
    for (product, product_type), count in combinations[schema].most_common(25):
        report.append(
            f"{product} || {product_type} | count={count}"
        )

    report.append("")

csv_path = DOCS / "day2_product_type_summary.csv"

with csv_path.open("w", newline="", encoding="utf-8-sig") as f:
    writer = csv.writer(f)
    writer.writerow([
        "schema", "product_type", "count", "example_record_ids"
    ])

    for schema in ("OLD", "NEW"):
        for value, count in type_counts[schema].most_common():
            writer.writerow([
                schema,
                value,
                count,
                ";".join(examples[(schema, value)])
            ])

report.extend([
    "INVALID FIELD DETAILS",
    "-" * 40
])

for line_no, error in invalid_types:
    report.append(f"Line {line_no}: {error}")

report.extend([
    "",
    "NOTE:",
    "This report identifies distributions and combinations only.",
    "A product-type combination is not automatically correct or incorrect.",
    "Semantic corrections require source-text review.",
    "No source records were modified."
])

report_path = DOCS / "day2_product_type_audit_report.txt"
report_path.write_text("\n".join(report), encoding="utf-8")

print("\nPRODUCT TYPE AUDIT COMPLETED")
print("=" * 45)
print(f"OLD records: {records['OLD']}")
print(f"NEW records: {records['NEW']}")
print(f"OLD distinct product types: {len(type_counts['OLD'])}")
print(f"NEW distinct product types: {len(type_counts['NEW'])}")
print(f"OLD empty product types: {empty_counts['OLD']}")
print(f"NEW empty product types: {empty_counts['NEW']}")
print(f"Report: {report_path}")
print(f"CSV: {csv_path}")
print("Original raw dataset was not modified.")