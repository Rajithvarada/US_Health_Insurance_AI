import json
from pathlib import Path
from collections import Counter, defaultdict

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "processed" / "entity_dataset_combined_raw_5000.jsonl"
DOCS = ROOT / "docs"

OLD_KNOWN = {"Pending", "Approved", "Rejected", "Withdrawn"}

NEW_KNOWN = {
    "Pending", "Approved", "Rejected", "Withdrawn",
    "Filed", "Under Review", "Disapproved",
    "Assigned to Analyst", "Accepted for Filing",
    "Acknowledged", "Submitted", "Accepted",
    "Pending Review", "Awaiting Response",
    "Pending Objection", "Informational Filing",
    "Open", "Objection Issued",
    "Pending Actuarial Review", "In Progress",
    "Under Actuarial Review", "Open - In Review",
    "Awaiting Carrier Response", "Approved with Modifications",
    "Objection Letter Sent", "Pending Department Action",
    "Open - Pending Response", "Pending Departmental Action",
    "Open - In Actuarial Review", "Pending Objection Response",
    "Withdrawn by Filer", "Open - Pending Legal Review",
    "Open - Actuarial Review", "Pending Final Sign-Off",
    "Open - Under Actuarial Examination", "In Actuarial Review",
    "Approved with Conditions", "Open - Under Review",
    "Pending Carrier Response", "Actuarial Review"
}

counts = defaultdict(Counter)
empty_counts = Counter()
record_examples = defaultdict(list)
invalid_records = []
total = Counter()

with RAW.open("r", encoding="utf-8-sig") as f:
    for line_no, line in enumerate(f, 1):
        if not line.strip():
            continue

        try:
            record = json.loads(line)
        except json.JSONDecodeError as e:
            invalid_records.append((line_no, str(e)))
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

        total[schema] += 1
        status = entities.get("filing_status", "")

        if not isinstance(status, str):
            invalid_records.append(
                (line_no, f"{record.get('id')}: non-string status")
            )
            continue

        if not status:
            empty_counts[schema] += 1
            continue

        counts[schema][status] += 1

        if len(record_examples[(schema, status)]) < 3:
            record_examples[(schema, status)].append(
                record.get("id", "UNKNOWN")
            )

report = [
    "DAY 2 - FILING STATUS NORMALIZATION AUDIT",
    "=" * 60,
    f"OLD records: {total['OLD']}",
    f"NEW records: {total['NEW']}",
    f"Invalid JSON / status records: {len(invalid_records)}",
    ""
]

for schema, known in (("OLD", OLD_KNOWN), ("NEW", NEW_KNOWN)):
    report.extend([
        f"[{schema} SCHEMA]",
        "-" * 40,
        f"Empty filing_status: {empty_counts[schema]}",
        f"Distinct populated statuses: {len(counts[schema])}",
        ""
    ])

    for status, count in counts[schema].most_common():
        classification = (
            "KNOWN" if status in known else "UNLISTED - REVIEW"
        )
        examples = ", ".join(record_examples[(schema, status)])
        report.append(
            f"{status} | count={count} | {classification} "
            f"| examples={examples}"
        )

    report.append("")

report.extend([
    "CROSS-SCHEMA SHARED STATUS VALUES",
    "-" * 40
])

shared = set(counts["OLD"]) & set(counts["NEW"])

for status in sorted(shared):
    report.append(
        f"{status}: OLD={counts['OLD'][status]}, "
        f"NEW={counts['NEW'][status]}"
    )

report.extend([
    "",
    "INVALID RECORD DETAILS",
    "-" * 40
])

for line_no, error in invalid_records:
    report.append(f"Line {line_no}: {error}")

report.extend([
    "",
    "NOTE:",
    "Internal normalization decisions must be resolved using source evidence and documented rules.",
"Senior approval is required for the Qwen-specific JSONL format and representative samples before training."
])

output = DOCS / "day2_status_audit_report.txt"
output.write_text("\n".join(report), encoding="utf-8")

print("\nSTATUS AUDIT COMPLETED")
print("=" * 40)
print(f"OLD records: {total['OLD']}")
print(f"NEW records: {total['NEW']}")
print(f"OLD distinct statuses: {len(counts['OLD'])}")
print(f"NEW distinct statuses: {len(counts['NEW'])}")
print(f"OLD empty statuses: {empty_counts['OLD']}")
print(f"NEW empty statuses: {empty_counts['NEW']}")
print(f"Report: {output}")
print("Original raw dataset was not modified.")