
import csv
import json
import re
from pathlib import Path
from collections import defaultdict
from difflib import SequenceMatcher

ROOT = Path(__file__).resolve().parents[2]

RAW_DIR = ROOT / "entity_extraction" / "data" / "raw"
AUDIT_DIR = ROOT / "entity_extraction" / "data" / "audit"

ALL_PAIRS_OUTPUT = AUDIT_DIR / "near_duplicate_candidates_v2_all_pairs.csv"
CANDIDATES_OUTPUT = AUDIT_DIR / "near_duplicate_candidates_v2.csv"

THRESHOLD = 0.85
records = []

# Load all canonical batch records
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


def opening_key(text):
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return " ".join(text.split()[:8])


def normalize_raw(text):
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return " ".join(text.split())


def normalize_masked(text):
    text = text.lower()

    # Mask dates
    text = re.sub(
        r"\b\d{4}-\d{2}-\d{2}\b",
        " DATE ",
        text
    )

    # Mask filing/reference identifiers
    text = re.sub(
        r"\b[A-Z0-9]+(?:-[A-Z0-9]+){1,}\b",
        " ID ",
        text,
        flags=re.I
    )

    # Mask remaining numbers
    text = re.sub(r"\b\d+\b", " NUM ", text)

    text = re.sub(r"[^a-z\s]", " ", text)
    return " ".join(text.split())


# Group records by their first eight normalized words
groups = defaultdict(list)

for record in records:
    key = opening_key(record["text"])
    groups[key].append(record)


# Compare every pair inside repeated opening groups
all_pairs = []

for group in groups.values():
    if len(group) < 2:
        continue

    for i in range(len(group)):
        for j in range(i + 1, len(group)):
            a = group[i]
            b = group[j]

            raw_score = SequenceMatcher(
                None,
                normalize_raw(a["text"]),
                normalize_raw(b["text"])
            ).ratio()

            masked_score = SequenceMatcher(
                None,
                normalize_masked(a["text"]),
                normalize_masked(b["text"])
            ).ratio()

            all_pairs.append({
                "id_1": a["id"],
                "id_2": b["id"],
                "raw_similarity": round(raw_score, 4),
                "masked_similarity": round(masked_score, 4),
                "text_1": a["text"],
                "text_2": b["text"]
            })


# Sort by masked similarity
all_pairs.sort(
    key=lambda x: x["masked_similarity"],
    reverse=True
)

# Keep all comparisons in a separate file
AUDIT_DIR.mkdir(parents=True, exist_ok=True)

fieldnames = [
    "id_1",
    "id_2",
    "raw_similarity",
    "masked_similarity",
    "text_1",
    "text_2"
]

with ALL_PAIRS_OUTPUT.open(
    "w", encoding="utf-8-sig", newline=""
) as file:
    writer = csv.DictWriter(file, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(all_pairs)


# Export threshold-based candidates separately
candidates = [
    row for row in all_pairs
    if row["masked_similarity"] >= THRESHOLD
]

with CANDIDATES_OUTPUT.open(
    "w", encoding="utf-8-sig", newline=""
) as file:
    writer = csv.DictWriter(file, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(candidates)


print("========== SECOND-PASS NEAR-DUPLICATE AUDIT ==========")
print("Total records:", len(records))
print("Repeated opening groups:", sum(
    1 for group in groups.values() if len(group) > 1
))
print("Total pairs compared:", len(all_pairs))
print("Candidate threshold:", THRESHOLD)
print("Candidate pairs:", len(candidates))
print("All pair scores:", ALL_PAIRS_OUTPUT)
print("Candidate report:", CANDIDATES_OUTPUT)
print("Source records modified: NO")
print("Original audit report overwritten: NO")
