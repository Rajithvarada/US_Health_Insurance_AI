
import csv
import json
import re
from pathlib import Path
from collections import defaultdict, Counter
from difflib import SequenceMatcher

ROOT = Path(__file__).resolve().parents[2]

RAW_DIR = ROOT / "entity_extraction" / "data" / "raw"
AUDIT_DIR = ROOT / "entity_extraction" / "data" / "audit"

OUTPUT_ALL = AUDIT_DIR / "near_duplicate_candidates_v3_all_pairs.csv"
OUTPUT_CANDIDATES = AUDIT_DIR / "near_duplicate_candidates_v3.csv"

THRESHOLD = 0.85
MIN_SHARED_BLOCKS = 2

records = []

# Load canonical records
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
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return " ".join(text.split())


def masked_normalize(text):
    text = text.lower()
    text = re.sub(r"\b\d{4}-\d{2}-\d{2}\b", " DATE ", text)
    text = re.sub(
        r"\b[A-Z0-9]+(?:-[A-Z0-9]+){1,}\b",
        " ID ",
        text,
        flags=re.I
    )
    text = re.sub(r"\b\d+\b", " NUM ", text)
    text = re.sub(r"[^a-z\s]", " ", text)
    return " ".join(text.split())


# Build complete narrative representations
for record in records:
    record["normalized"] = normalize(record["text"])
    record["masked"] = masked_normalize(record["text"])
    words = record["normalized"].split()

    # Two-word phrases across the full narrative
    record["blocks"] = set(
        " ".join(words[i:i + 2])
        for i in range(len(words) - 1)
    )


# Inverted index: phrase -> records containing phrase
inverted = defaultdict(list)

for index, record in enumerate(records):
    for block in record["blocks"]:
        inverted[block].append(index)


# Remove extremely common phrases to reduce noise
MAX_BLOCK_FREQUENCY = 50

pair_shared_blocks = defaultdict(int)

for block, indices in inverted.items():
    if len(indices) < 2 or len(indices) > MAX_BLOCK_FREQUENCY:
        continue

    for i in range(len(indices)):
        for j in range(i + 1, len(indices)):
            a, b = sorted((indices[i], indices[j]))
            pair_shared_blocks[(a, b)] += 1


# Compare candidate pairs
results = []

for (i, j), shared_count in pair_shared_blocks.items():
    if shared_count < MIN_SHARED_BLOCKS:
        continue

    a = records[i]
    b = records[j]

    raw_score = SequenceMatcher(
        None,
        a["normalized"],
        b["normalized"]
    ).ratio()

    masked_score = SequenceMatcher(
        None,
        a["masked"],
        b["masked"]
    ).ratio()

    results.append({
        "id_1": a["id"],
        "id_2": b["id"],
        "shared_blocks": shared_count,
        "raw_similarity": round(raw_score, 4),
        "masked_similarity": round(masked_score, 4),
        "text_1": a["text"],
        "text_2": b["text"]
    })


results.sort(
    key=lambda x: (
        x["masked_similarity"],
        x["shared_blocks"]
    ),
    reverse=True
)

AUDIT_DIR.mkdir(parents=True, exist_ok=True)

fieldnames = [
    "id_1",
    "id_2",
    "shared_blocks",
    "raw_similarity",
    "masked_similarity",
    "text_1",
    "text_2"
]

# Preserve all generated pair comparisons
with OUTPUT_ALL.open(
    "w", encoding="utf-8-sig", newline=""
) as file:
    writer = csv.DictWriter(file, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(results)

# Threshold-based candidates
candidates = [
    row for row in results
    if row["masked_similarity"] >= THRESHOLD
]

with OUTPUT_CANDIDATES.open(
    "w", encoding="utf-8-sig", newline=""
) as file:
    writer = csv.DictWriter(file, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(candidates)

print("========== V3 MULTI-BLOCK AUDIT ==========")
print("Total records:", len(records))
print("Unique two-word blocks:", len(inverted))
print("Potential pairs generated:", len(pair_shared_blocks))
print("Pairs passing shared-block filter:", len(results))
print("Similarity threshold:", THRESHOLD)
print("Candidate pairs:", len(candidates))
print("All comparisons:", OUTPUT_ALL)
print("Candidate report:", OUTPUT_CANDIDATES)
print("Source records modified: NO")
print("V1/V2 reports overwritten: NO")
