import json
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "processed" / "entity_dataset_combined_raw_5000.jsonl"
DOCS = ROOT / "docs"
DOCS.mkdir(exist_ok=True)

EXPECTED_LABELS = {
    "COMPANY_NAME",
    "NAIC_CODE",
    "FILING_TYPE",
    "SERFF_ID",
    "JURISDICTION",
    "CITY",
    "TOI",
    "LINE_OF_BUSINESS",
    "FILING_STATUS",
    "SUBMISSION_DATE",
    "EFFECTIVE_DATE"
}

span_records = []
invalid_json = []

with RAW.open("r", encoding="utf-8-sig") as f:
    for line_no, line in enumerate(f, 1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except json.JSONDecodeError as e:
            invalid_json.append((line_no, str(e)))
            continue

        if isinstance(record.get("entities"), list):
            span_records.append(record)

issues = []
label_counts = Counter()
missing_label_records = Counter()
offset_valid = 0
offset_invalid = 0
text_match = 0
text_mismatch = 0
duplicate_spans = 0
total_spans = 0

for record in span_records:
    record_id = record.get("id", "UNKNOWN")
    source_text = record.get("text", "")
    entities = record.get("entities", [])

    seen_spans = set()
    record_labels = set()

    for index, entity in enumerate(entities):
        total_spans += 1

        if not isinstance(entity, dict):
            issues.append(
                f"{record_id}: Entity {index} is not a dictionary"
            )
            continue

        label = entity.get("label")
        span_text = entity.get("text")
        start = entity.get("start")
        end = entity.get("end")

        if isinstance(label, str):
            label_counts[label] += 1
            record_labels.add(label)
        else:
            issues.append(
                f"{record_id}: Entity {index} has missing/invalid label"
            )

        if not isinstance(span_text, str):
            issues.append(
                f"{record_id}: Entity {index} has invalid text"
            )
            continue

        if (
            not isinstance(start, int)
            or isinstance(start, bool)
            or not isinstance(end, int)
            or isinstance(end, bool)
        ):
            offset_invalid += 1
            issues.append(
                f"{record_id}: Entity {index} has non-integer offsets"
            )
            continue

        if start < 0 or end < start or end > len(source_text):
            offset_invalid += 1
            issues.append(
                f"{record_id}: Entity {index} invalid range "
                f"start={start}, end={end}, text_length={len(source_text)}"
            )
            continue

        offset_valid += 1
        extracted = source_text[start:end]

        if extracted == span_text:
            text_match += 1
        else:
            text_mismatch += 1
            issues.append(
                f"{record_id}: Entity {index} text mismatch | "
                f"stored={span_text!r} | extracted={extracted!r} | "
                f"start={start} end={end}"
            )

        signature = (label, start, end, span_text)

        if signature in seen_spans:
            duplicate_spans += 1
            issues.append(
                f"{record_id}: Duplicate span {signature}"
            )

        seen_spans.add(signature)

    missing = EXPECTED_LABELS - record_labels

    for label in missing:
        missing_label_records[label] += 1

report = []
report.append("DAY 2 - SPAN ANNOTATION INTEGRITY AUDIT")
report.append("=" * 60)
report.append(f"Span-list records: {len(span_records)}")
report.append(f"Invalid JSON lines: {len(invalid_json)}")
report.append(f"Total spans: {total_spans}")
report.append(f"Valid offset ranges: {offset_valid}")
report.append(f"Invalid offset ranges: {offset_invalid}")
report.append(f"Exact text matches: {text_match}")
report.append(f"Text mismatches: {text_mismatch}")
report.append(f"Duplicate spans: {duplicate_spans}")
report.append("")
report.append("LABEL COUNTS")
report.append("-" * 40)

for label, count in label_counts.most_common():
    report.append(f"{label}: {count}")

report.append("")
report.append("RECORDS MISSING EACH EXPECTED LABEL")
report.append("-" * 40)

for label in sorted(EXPECTED_LABELS):
    report.append(
        f"{label}: {missing_label_records[label]}"
    )

report.append("")
report.append("DETAILED ISSUES")
report.append("-" * 40)

if issues:
    report.extend(issues)
else:
    report.append("No span integrity issues detected.")

report_path = DOCS / "day2_span_integrity_report.txt"
report_path.write_text("\n".join(report), encoding="utf-8")

print("\nSPAN INTEGRITY AUDIT COMPLETED")
print("=" * 45)
print(f"Span-list records: {len(span_records)}")
print(f"Total spans: {total_spans}")
print(f"Invalid offsets: {offset_invalid}")
print(f"Text mismatches: {text_mismatch}")
print(f"Duplicate spans: {duplicate_spans}")
print(f"Total issues: {len(issues)}")
print(f"Report: {report_path}")
print("\nOriginal raw dataset was not modified.")