
import json
from pathlib import Path
from collections import Counter

from transformers import AutoTokenizer


ROOT = Path(__file__).resolve().parents[2]

MODEL_ID = "Qwen/Qwen2.5-1.5B-Instruct"
MAX_LENGTH = 1024

PROMPT_FILE = (
    ROOT / "entity_extraction" / "configs"
    / "qwen_new_schema_approval_prompt.txt"
)

SPLIT_DIR = ROOT / "entity_extraction" / "data" / "splits"

OUTPUT_DIR = (
    ROOT / "entity_extraction" / "data" / "processed"
    / "qwen_new_schema"
)

SPLITS = {
    "train": SPLIT_DIR / "train.jsonl",
    "validation": SPLIT_DIR / "validation.jsonl",
}

EXPECTED_KEYS = {
    "carrier",
    "jurisdiction",
    "product",
    "product_type",
    "filing_id",
    "state_tracking_number",
    "filing_type",
    "filing_status",
    "submission_date",
    "requested_effective_date",
    "disposition_date",
    "toi_code",
    "sub_toi_code",
}


def load_prompt():
    return PROMPT_FILE.read_text(encoding="utf-8").strip()


def convert_split(name, input_file, prompt, tokenizer):
    print(f"\nProcessing {name} split...")

    if not input_file.exists():
        raise FileNotFoundError(input_file)

    records = []
    seen_ids = set()
    token_lengths = []
    over_limit = []

    with input_file.open("r", encoding="utf-8-sig") as infile:
        for line_number, line in enumerate(infile, start=1):
            if not line.strip():
                continue

            row = json.loads(line)

            record_id = row.get("id")
            source_text = row.get("text")
            entities = row.get("entities")

            if not record_id:
                raise ValueError(f"Missing ID at line {line_number}")

            if record_id in seen_ids:
                raise ValueError(f"Duplicate ID: {record_id}")

            seen_ids.add(record_id)

            if not isinstance(source_text, str) or not source_text.strip():
                raise ValueError(f"Invalid source text: {record_id}")

            if not isinstance(entities, dict):
                raise ValueError(f"Invalid entities: {record_id}")

            if set(entities.keys()) != EXPECTED_KEYS:
                raise ValueError(f"Schema mismatch: {record_id}")

            if not all(isinstance(v, str) for v in entities.values()):
                raise ValueError(f"Non-string entity value: {record_id}")

            expected_output = json.dumps(
                entities,
                ensure_ascii=False
            )

            messages = [
                {"role": "system", "content": prompt},
                {"role": "user", "content": source_text},
                {"role": "assistant", "content": expected_output},
            ]

            formatted_text = tokenizer.apply_chat_template(
                messages,
                tokenize=False,
                add_generation_prompt=False
            )

            token_count = len(
                tokenizer(
                    formatted_text,
                    add_special_tokens=False,
                    truncation=False
                )["input_ids"]
            )

            token_lengths.append(token_count)

            if token_count > MAX_LENGTH:
                over_limit.append((record_id, token_count))

            records.append({
                "id": record_id,
                "text": formatted_text
            })

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    output_file = OUTPUT_DIR / f"{name}.jsonl"

    with output_file.open("w", encoding="utf-8") as outfile:
        for record in records:
            outfile.write(
                json.dumps(record, ensure_ascii=False) + "\n"
            )

    print("Input records:", len(records))
    print("Unique IDs:", len(seen_ids))
    print("Output:", output_file)
    print("Minimum tokens:", min(token_lengths))
    print("Maximum tokens:", max(token_lengths))
    print("Average tokens:", round(sum(token_lengths) / len(token_lengths), 2))
    print("Records above 1024 tokens:", len(over_limit))

    if over_limit:
        print("Over-limit examples:")
        for record_id, count in over_limit[:10]:
            print(f"  {record_id}: {count} tokens")

    return seen_ids, len(records), len(over_limit)


def main():
    print("Loading approved NEW-schema prompt...")
    prompt = load_prompt()

    if not prompt:
        raise ValueError("System prompt is empty")

    print("Loading Qwen tokenizer...")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)

    split_ids = {}
    total_records = 0

    for name, input_file in SPLITS.items():
        ids, count, over_limit = convert_split(
            name, input_file, prompt, tokenizer
        )
        split_ids[name] = ids
        total_records += count

    overlap = split_ids["train"] & split_ids["validation"]

    if overlap:
        raise ValueError(f"Train-validation overlap: {sorted(overlap)[:10]}")

    print("\n=== CONVERSION SUMMARY ===")
    print("Train:", len(split_ids["train"]))
    print("Validation:", len(split_ids["validation"]))
    print("Total converted:", total_records)
    print("Train-validation overlap:", len(overlap))
    print("Test split: NOT TOUCHED")
    print("Output directory:", OUTPUT_DIR)

    print("\nConversion completed. Review token-length warnings before training.")


if __name__ == "__main__":
    main()
