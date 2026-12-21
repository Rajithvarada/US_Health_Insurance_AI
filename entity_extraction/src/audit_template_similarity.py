
import csv
import json
import re
from pathlib import Path
from collections import defaultdict, Counter
from itertools import combinations
from difflib import SequenceMatcher

ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / "entity_extraction" / "data" / "raw"
OUTPUT_DIR = ROOT / "entity_extraction" / "data" / "audit"

OUTPUT = OUTPUT_DIR / "template_similarity_candidates.csv"
SUMMARY = OUTPUT_DIR / "template_similarity_summary.txt"

SHINGLE_SIZE = 5
MAX_SHINGLE_FREQUENCY = 5
MAX_CANDIDATES = 100000
SEQUENCE_THRESHOLD = 0.78
TOKEN_THRESHOLD = 0.65


def normalize(text):
    text = text.lower()
    text = re.sub(r"\b\d{4}-\d{2}-\d{2}\b", " DATE ", text)
    text = re.sub(r"\b[A-Z]{2,}-[\w-]+\b", " ID ", text, flags=re.I)
    text = re.sub(r"\b\d+\b", " NUM ", text)
    text = re.sub(r"[^a-z\s]", " ", text)
    return " ".join(text.split())


def shingles(text):
    padded = f"  {text}  "
    return {
        padded[i:i + SHINGLE_SIZE]
        for i in range(len(padded) - SHINGLE_SIZE + 1)
    }


def token_similarity(a, b):
    wa = set(a.split())
    wb = set(b.split())

    if not wa or not wb:
        return 0.0

    return len(wa & wb) / len(wa | wb)


records = []

for path in sorted(RAW_DIR.glob("entity_batch_*.jsonl")):
    if not re.fullmatch(r"entity_batch_\d{3}\.jsonl", path.name):
        continue

    with path.open("r", encoding="utf-8-sig") as file:
        for line in file:
            if line.strip():
                row = json.loads(line)
                normalized = normalize(row["text"])

                records.append({
                    "id": row["id"],
                    "text": row["text"].strip(),
                    "normalized": normalized
                })

print("Records loaded:", len(records))

# Generate shingles and count their document frequency.
record_shingles = []
shingle_frequency = Counter()

for record in records:
    current = shingles(record["normalized"])
    record_shingles.append(current)
    shingle_frequency.update(current)

# Ignore extremely common shingles.
index = defaultdict(list)

for i, current in enumerate(record_shingles):
    for shingle in current:
        if shingle_frequency[shingle] <= MAX_SHINGLE_FREQUENCY:
            index[shingle].append(i)

print("Rare-shingle index built.")

# Generate unique candidate pairs.
candidate_pairs = set()

for indexes in index.values():
    if len(indexes) < 2:
        continue

    for i, j in combinations(indexes, 2):
        candidate_pairs.add((i, j))

print("Candidate pairs generated:", len(candidate_pairs))

if len(candidate_pairs) > MAX_CANDIDATES:
    raise RuntimeError(
        "Candidate limit exceeded. Reduce MAX_SHINGLE_FREQUENCY "
        "and rerun. No output was overwritten."
    )

results = []

for count, (i, j) in enumerate(sorted(candidate_pairs), start=1):
    a = records[i]
    b = records[j]

    # Fast upper-bound check before the full similarity calculation.
    matcher = SequenceMatcher(
        None,
        a["normalized"],
        b["normalized"],
        autojunk=True
    )

    if matcher.quick_ratio() < SEQUENCE_THRESHOLD:
        continue

    token_score = token_similarity(
        a["normalized"],
        b["normalized"]
    )

    if token_score < TOKEN_THRESHOLD:
        continue

    sequence_score = matcher.ratio()

    if sequence_score >= SEQUENCE_THRESHOLD:
        results.append({
            "id_1": a["id"],
            "id_2": b["id"],
            "sequence_similarity": round(sequence_score, 4),
            "token_similarity": round(token_score, 4),
            "text_1": a["text"],
            "text_2": b["text"]
        })

    if count % 10000 == 0:
        print(
            f"Compared {count}/{len(candidate_pairs)} candidate pairs"
        )

results.sort(
    key=lambda x: x["sequence_similarity"],
    reverse=True
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

with OUTPUT.open("w", encoding="utf-8-sig", newline="") as file:
    writer = csv.DictWriter(
        file,
        fieldnames=[
            "id_1",
            "id_2",
            "sequence_similarity",
            "token_similarity",
            "text_1",
            "text_2"
        ]
    )
    writer.writeheader()
    writer.writerows(results)

summary = [
    "===== OPTIMIZED TEMPLATE SIMILARITY AUDIT =====",
    f"Canonical records: {len(records)}",
    f"Candidate pairs generated: {len(candidate_pairs)}",
    f"Candidate pairs reported: {len(results)}",
    f"Rare-shingle frequency limit: {MAX_SHINGLE_FREQUENCY}",
    f"Maximum candidates: {MAX_CANDIDATES}",
    f"Sequence threshold: {SEQUENCE_THRESHOLD}",
    f"Token Jaccard threshold: {TOKEN_THRESHOLD}",
    "Method: rare character 5-gram candidate generation",
    "Similarity: SequenceMatcher quick pre-check + ratio",
    "Manual review: REQUIRED",
    "Duplicate decision: NOT AUTOMATIC",
    "Raw dataset modified: NO",
    f"Candidate CSV: {OUTPUT}"
]

SUMMARY.write_text("\n".join(summary) + "\n", encoding="utf-8")

print("\n".join(summary))
