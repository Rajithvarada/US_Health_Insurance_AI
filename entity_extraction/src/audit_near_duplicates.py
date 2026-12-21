
import json
import re
from pathlib import Path
from difflib import SequenceMatcher
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / "entity_extraction" / "data" / "raw"
OUTPUT = ROOT / "entity_extraction" / "data" / "audit" / "near_duplicate_candidates.csv"

records = []

for path in sorted(RAW_DIR.glob("entity_batch_*.jsonl")):
    if not re.fullmatch(r"entity_batch_\d{3}\.jsonl", path.name):
        continue

    with path.open("r", encoding="utf-8-sig") as file:
        for line in file:
            if line.strip():
                row = json.loads(line)
                records.append({
                    "id": row["id"],
                    "text": row["text"].strip()
                })

def normalize(text):
    text = text.lower()
    text = re.sub(r"\b\d{4}-\d{2}-\d{2}\b", " DATE ", text)
    text = re.sub(r"\b[A-Z]{2,}-[\w-]+\b", " ID ", text, flags=re.I)
    text = re.sub(r"\b\d+\b", " NUM ", text)
    text = re.sub(r"[^a-z\s]", " ", text)
    return " ".join(text.split())

normalized = [(r["id"], r["text"], normalize(r["text"])) for r in records]

# Group records by first five normalized words to reduce comparisons.
groups = defaultdict(list)
for record in normalized:
    words = record[2].split()
    key = " ".join(words[:5])
    groups[key].append(record)

candidates = []
compared = set()

for group in groups.values():
    if len(group) < 2:
        continue

    for i in range(len(group)):
        for j in range(i + 1, len(group)):
            a = group[i]
            b = group[j]

            pair = tuple(sorted((a[0], b[0])))
            if pair in compared:
                continue
            compared.add(pair)

            similarity = SequenceMatcher(
                None, a[2], b[2]
            ).ratio()

            if similarity >= 0.85:
                candidates.append({
                    "id_1": a[0],
                    "id_2": b[0],
                    "similarity": round(similarity, 4),
                    "text_1": a[1],
                    "text_2": b[1]
                })

OUTPUT.parent.mkdir(parents=True, exist_ok=True)

with OUTPUT.open("w", encoding="utf-8-sig", newline="") as file:
    import csv
    writer = csv.DictWriter(
        file,
        fieldnames=["id_1", "id_2", "similarity", "text_1", "text_2"]
    )
    writer.writeheader()
    writer.writerows(sorted(
        candidates,
        key=lambda x: x["similarity"],
        reverse=True
    ))

print("Total canonical records:", len(records))
print("Candidate pairs:", len(candidates))
print("Threshold:", 0.85)
print("Report:", OUTPUT)
