import json
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "processed" / "entity_dataset_combined_raw_5000.jsonl"
DOCS = ROOT / "docs"
DOCS.mkdir(exist_ok=True)

KEYWORDS = [
    "medicaid",
    "group",
    "employer",
    "auto",
    "umbrella",
    "flood",
    "homeowners"
]

results = []
invalid = []

with RAW.open("r", encoding="utf-8-sig") as f:
    for line_no, line in enumerate(f, 1):
        if not line.strip():
            continue

        try:
            record = json.loads(line)
        except json.JSONDecodeError as e:
            invalid.append(f"Line {line_no}: {e}")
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

        product = entities.get("product", "")
        product_type = entities.get("product_type", "")
        source_text = record.get("text", "")

        if not isinstance(product, str):
            product = ""
        if not isinstance(product_type, str):
            product_type = ""
        if not isinstance(source_text, str):
            source_text = ""

        matched = [
            keyword for keyword in KEYWORDS
            if keyword in product.lower()
        ]

        if matched:
            results.append({
                "record_id": record.get("id", ""),
                "schema": schema,
                "product": product,
                "product_type": product_type,
                "matched_keywords": ";".join(matched),
                "source_text": source_text
            })

csv_path = DOCS / "day2_product_type_manual_review.csv"

with csv_path.open("w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(
        f,
        fieldnames=[
            "record_id",
            "schema",
            "product",
            "product_type",
            "matched_keywords",
            "source_text"
        ]
    )
    writer.writeheader()
    writer.writerows(results)

report = [
    "DAY 2 - PRODUCT TYPE MANUAL REVIEW EXTRACTION",
    "=" * 60,
    f"Review candidates: {len(results)}",
    f"Invalid JSON records: {len(invalid)}",
    "",
    "Records are selected using product-name keywords only.",
    "Keyword matches are not proof of incorrect annotation.",
    "Each record must be reviewed against its complete source text.",
    "No source records were modified.",
    "",
    "OUTPUT CSV:",
    str(csv_path),
    "",
    "REVIEW CANDIDATES",
    "-" * 60
]

for item in results:
    report.extend([
        "",
        f"ID: {item['record_id']} | Schema: {item['schema']}",
        f"Product: {item['product']}",
        f"Product Type: {item['product_type']}",
        f"Keywords: {item['matched_keywords']}",
        f"Source: {item['source_text']}"
    ])

report_path = DOCS / "day2_product_type_manual_review_report.txt"
report_path.write_text("\n".join(report), encoding="utf-8")

print("\nPRODUCT TYPE MANUAL REVIEW EXTRACTION COMPLETED")
print("=" * 55)
print(f"Review candidates: {len(results)}")
print(f"Invalid JSON records: {len(invalid)}")
print(f"CSV: {csv_path}")
print(f"Report: {report_path}")
print("Original raw dataset was not modified.")