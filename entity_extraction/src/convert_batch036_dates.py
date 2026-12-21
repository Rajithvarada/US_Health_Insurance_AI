import json
from pathlib import Path
from datetime import datetime

DATA = Path("entity_extraction/data/raw/entity_batch_036.jsonl")

DATE_FIELDS = [
    "submission_date",
    "requested_effective_date",
    "disposition_date",
]

lines = DATA.read_text(encoding="utf-8-sig").splitlines()

output = []
changed = 0

for line in lines:
    record = json.loads(line)

    for field in DATE_FIELDS:
        value = record["entities"].get(field, "")

        if value:
            converted = datetime.strptime(
                value, "%B %d, %Y"
            ).strftime("%Y-%m-%d")

            record["entities"][field] = converted
            changed += 1

    output.append(json.dumps(record, ensure_ascii=False))

DATA.write_text("\n".join(output) + "\n", encoding="utf-8")

print("Records:", len(output))
print("Date values converted:", changed)
print("Sample:", json.loads(output[0])["entities"])