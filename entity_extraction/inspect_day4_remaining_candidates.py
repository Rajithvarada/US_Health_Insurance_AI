import json
from pathlib import Path

ids = ["ENT01527", "ENT00323", "ENT03265", "ENT04930"]

def load(path):
    with open(path, encoding="utf-8-sig") as f:
        return {
            r["id"]: json.loads(line)
            for line in f
            if line.strip()
            for r in [json.loads(line)]
        }

original = load("data/splits/test.jsonl")
provisional = load("data/audit/day4_ground_truth_test_provisional.jsonl")

for rid in ids:
    print("\n" + "=" * 100)
    print("RECORD:", rid)

    if rid not in original or rid not in provisional:
        print("MISSING RECORD")
        continue

    old = original[rid]
    new = provisional[rid]

    print("\nORIGINAL ENTITIES:")
    print(json.dumps(old["entities"], indent=2, ensure_ascii=False))

    print("\nPROVISIONAL ENTITIES:")
    print(json.dumps(new["entities"], indent=2, ensure_ascii=False))

    print("\nSOURCE TEXT:")
    print(old["text"])

print("\nINSPECTION ONLY - NO FILES MODIFIED")
