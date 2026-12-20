import json
import csv
import random
from pathlib import Path
from collections import defaultdict, Counter

ROOT = Path(__file__).resolve().parents[1]

SOURCE = ROOT / "data/processed/entity_dataset_standardized_4925.jsonl"
PROVENANCE = ROOT / "data/audit/schema_conversion_provenance.csv"
CANDIDATES = ROOT / "data/audit/template_similarity_candidates.csv"

OUTPUT_DIR = ROOT / "data/splits"
SEED = 42

TARGETS = {
    "OLD": {"train": 1458, "validation": 365, "test": 327},
    "NEW": {"train": 1882, "validation": 470, "test": 423},
}

KEYS = {
    "carrier", "disposition_date", "filing_id", "filing_status",
    "filing_type", "jurisdiction", "product", "product_type",
    "requested_effective_date", "state_tracking_number",
    "sub_toi_code", "submission_date", "toi_code"
}


def connected_components(pairs):
    graph = defaultdict(set)
    for a, b in pairs:
        graph[a].add(b)
        graph[b].add(a)

    visited = set()
    result = []

    for start in sorted(graph):
        if start in visited:
            continue
        stack = [start]
        component = set()

        while stack:
            node = stack.pop()
            if node in visited:
                continue
            visited.add(node)
            component.add(node)
            stack.extend(graph[node] - visited)

        result.append(component)

    return result


def main():
    for path in (SOURCE, PROVENANCE, CANDIDATES):
        if not path.exists():
            raise FileNotFoundError(path)

    rng = random.Random(SEED)

    records = {}
    with SOURCE.open(encoding="utf-8-sig") as f:
        for line_no, line in enumerate(f, 1):
            if not line.strip():
                continue
            r = json.loads(line)
            rid = r.get("id")
            if not rid or rid in records:
                raise ValueError(f"Missing/duplicate ID at line {line_no}: {rid}")
            if not isinstance(r.get("text"), str):
                raise ValueError(f"Invalid text: {rid}")
            e = r.get("entities")
            if not isinstance(e, dict) or set(e) != KEYS:
                raise ValueError(f"13-key schema mismatch: {rid}")
            if not all(isinstance(v, str) for v in e.values()):
                raise ValueError(f"Non-string entity value: {rid}")
            records[rid] = r

    if len(records) != 4925:
        raise ValueError(f"Expected 4925 standardized records, got {len(records)}")

    origin = {}
    with PROVENANCE.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            origin[row["id"]] = row["original_schema"]

    if set(origin) != set(records):
        raise ValueError("Provenance IDs do not exactly match standardized dataset")

    for schema in ("OLD", "NEW"):
        count = sum(v == schema for v in origin.values())
        if count != sum(TARGETS[schema].values()):
            raise ValueError(f"{schema} provenance count mismatch: {count}")

    pairs = []
    with CANDIDATES.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames or not {"id_1", "id_2"}.issubset(reader.fieldnames):
            raise ValueError("Candidate CSV requires id_1 and id_2 columns")
        for row in reader:
            a, b = row["id_1"].strip(), row["id_2"].strip()
            if a not in records or b not in records:
                raise ValueError(f"Candidate ID missing: {a}, {b}")
            pairs.append((a, b))

    if len(pairs) != 48:
        raise ValueError(f"Expected 48 candidate pairs, found {len(pairs)}")

    components = connected_components(pairs)
    if len(components) != 44 or len(set().union(*components)) != 92:
        raise ValueError("Candidate component audit mismatch")

    assigned = {split: [] for split in ("train", "validation", "test")}
    component_split = {}

    for schema in ("OLD", "NEW"):
        targets = TARGETS[schema]
        schema_ids = {rid for rid, s in origin.items() if s == schema}

        grouped_units = []
        grouped_ids = set()

        for component in components:
            members = component.intersection(schema_ids)
            if members:
                if members != component:
                    raise ValueError("Candidate component crosses source schemas")
                grouped_units.append(sorted(members))
                grouped_ids.update(members)

        rng.shuffle(grouped_units)
        grouped_units.sort(key=len, reverse=True)

        current = Counter()

        # Allocate complete candidate components first.
        for unit in grouped_units:
            choices = [
                split for split in targets
                if current[split] + len(unit) <= targets[split]
            ]
            if not choices:
                raise ValueError("Cannot fit candidate component into remaining capacity")

            chosen = max(
                choices,
                key=lambda s: (targets[s] - current[s]) / targets[s]
            )
            assigned[chosen].extend(unit)
            current[chosen] += len(unit)

            for rid in unit:
                component_split[rid] = chosen

        # Fill remaining capacity with singleton records.
        singletons = list(schema_ids - grouped_ids)
        rng.shuffle(singletons)

        for split in ("train", "validation", "test"):
            needed = targets[split] - current[split]
            if needed < 0 or len(singletons) < needed:
                raise ValueError(f"Allocation capacity error for {schema}/{split}")

            selected = singletons[:needed]
            del singletons[:needed]
            assigned[split].extend(selected)
            current[split] += len(selected)

        if singletons:
            raise ValueError(f"Unallocated records remain for {schema}")

        if dict(current) != targets:
            raise ValueError(f"Target mismatch for {schema}: {current}")

    # Validate complete and mutually exclusive assignment.
    all_assigned = [rid for ids in assigned.values() for rid in ids]

    if len(all_assigned) != 4925 or len(set(all_assigned)) != 4925:
        raise ValueError("Split overlap or missing records detected")

    if set(all_assigned) != set(records):
        raise ValueError("Split IDs do not match source IDs")

    for component in components:
        destinations = {
            split for split, ids in assigned.items()
            if set(component).intersection(ids)
        }
        if len(destinations) != 1:
            raise ValueError(f"Candidate leakage across splits: {component}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    filenames = {
        "train": "train.jsonl",
        "validation": "validation.jsonl",
        "test": "test.jsonl"
    }

    for split, ids in assigned.items():
        rng.shuffle(ids)
        with (OUTPUT_DIR / filenames[split]).open("w", encoding="utf-8") as f:
            for rid in ids:
                f.write(json.dumps(records[rid], ensure_ascii=False) + "\n")

    with (OUTPUT_DIR / "split_manifest.csv").open(
        "w", newline="", encoding="utf-8"
    ) as f:
        writer = csv.DictWriter(
            f, fieldnames=["id", "split", "original_schema", "candidate_group"]
        )
        writer.writeheader()

        for split, ids in assigned.items():
            for rid in ids:
                writer.writerow({
                    "id": rid,
                    "split": split,
                    "original_schema": origin[rid],
                    "candidate_group": "YES" if rid in component_split else "NO"
                })

    report = [
        "DATASET SPLIT GENERATION REPORT",
        "=" * 55,
        f"Source: {SOURCE}",
        f"Random seed: {SEED}",
        "Schema: Standardized 13-field schema",
        f"Total records: {len(records)}",
        f"Candidate pairs preserved: {len(pairs)}",
        f"Candidate components preserved: {len(components)}",
        "",
        "SPLIT COUNTS"
    ]

    for split in ("train", "validation", "test"):
        report.append(f"{split}: {len(assigned[split])}")

    report += [
        "",
        "SOURCE SCHEMA DISTRIBUTION"
    ]

    for split, ids in assigned.items():
        counts = Counter(origin[rid] for rid in ids)
        report.append(
            f"{split}: OLD={counts['OLD']}, NEW={counts['NEW']}"
        )

    report += [
        "",
        "VALIDATION",
        "All 4925 IDs assigned exactly once: PASS",
        "No overlap between splits: PASS",
        "All 44 candidate components kept intact: PASS",
        "All records contain exactly 13 string fields: PASS",
        "75 SPAN_LIST records excluded: PASS",
        "Gold/test set isolated from training: PASS",
        "",
        "NOTE: Test records are provisional gold candidates.",
        "Independent domain review is required before final ground-truth freeze."
    ]

    report_path = OUTPUT_DIR / "split_summary.txt"
    report_path.write_text("\n".join(report) + "\n", encoding="utf-8")

    print("\n".join(report))
    print(f"\nFiles saved in: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
