import json
from pathlib import Path
from transformers import AutoTokenizer

ROOT = Path(__file__).resolve().parents[2]

MODEL_ID = "Qwen/Qwen2.5-1.5B-Instruct"
MAX_LENGTH = 1024

PROMPT_FILE = ROOT / "entity_extraction/configs/entity_extraction_system_prompt.txt"
SPLIT_DIR = ROOT / "entity_extraction/data/splits"
OUTPUT_DIR = ROOT / "entity_extraction/data/processed"

EXPECTED_KEYS = {
    "carrier", "jurisdiction", "product", "product_type",
    "filing_id", "state_tracking_number", "filing_type",
    "filing_status", "submission_date", "requested_effective_date",
    "disposition_date", "toi_code", "sub_toi_code"
}

EXPECTED_COUNTS = {
    "train": 3340,
    "validation": 835
}


def load_rows(path):
    rows = []
    with path.open("r", encoding="utf-8-sig") as file:
        for line_number, line in enumerate(file, start=1):
            if not line.strip():
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise ValueError(
                    f"{path.name}, line {line_number}: invalid JSON: {exc}"
                )
    return rows


def convert_split(split, tokenizer, system_prompt):
    source = SPLIT_DIR / f"{split}.jsonl"
    output = OUTPUT_DIR / f"entity_dataset_qwen_sft_{split}.jsonl"

    if output.exists():
        raise FileExistsError(
            f"Refusing to overwrite existing output: {output}"
        )

    rows = load_rows(source)

    if len(rows) != EXPECTED_COUNTS[split]:
        raise ValueError(
            f"{split}: expected {EXPECTED_COUNTS[split]}, got {len(rows)}"
        )

    seen_ids = set()
    converted = []
    lengths = []

    for index, row in enumerate(rows, start=1):
        record_id = row.get("id")
        text = row.get("text")
        entities = row.get("entities")

        if not isinstance(record_id, str) or not record_id:
            raise ValueError(f"{split}, row {index}: invalid ID")

        if record_id in seen_ids:
            raise ValueError(f"{split}: duplicate ID {record_id}")
        seen_ids.add(record_id)

        if not isinstance(text, str) or not text.strip():
            raise ValueError(f"{split}, {record_id}: empty source text")

        if not isinstance(entities, dict) or set(entities) != EXPECTED_KEYS:
            raise ValueError(f"{split}, {record_id}: entity schema mismatch")

        if any(not isinstance(value, str) for value in entities.values()):
            raise ValueError(f"{split}, {record_id}: non-string entity value")

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": text},
            {
                "role": "assistant",
                "content": json.dumps(entities, ensure_ascii=False)
            }
        ]

        formatted = tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=False
        )

        tokenized = tokenizer.apply_chat_template(
            messages,
            tokenize=True,
            add_generation_prompt=False,
            return_dict=True
        )

        token_count = len(tokenized["input_ids"])

        if token_count > MAX_LENGTH:
            raise ValueError(
                f"{split}, {record_id}: {token_count} tokens exceeds "
                f"MAX_LENGTH={MAX_LENGTH}; no truncation performed"
            )

        converted.append({"text": formatted})
        lengths.append(token_count)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    temporary = output.with_suffix(".jsonl.tmp")
    with temporary.open("w", encoding="utf-8", newline="\n") as file:
        for record in converted:
            file.write(json.dumps(record, ensure_ascii=False) + "\n")

    temporary.replace(output)

    print(f"\n{split.upper()} CONVERSION")
    print("Source records:", len(rows))
    print("Converted records:", len(converted))
    print("Unique IDs:", len(seen_ids))
    print("Minimum tokens:", min(lengths))
    print("Maximum tokens:", max(lengths))
    print("Above limit:", sum(x > MAX_LENGTH for x in lengths))
    print("Output:", output)


def main():
    print("Loading prompt...")
    system_prompt = PROMPT_FILE.read_text(encoding="utf-8-sig").strip()

    print("Loading Qwen tokenizer...")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)

    if not tokenizer.chat_template:
        raise RuntimeError("Qwen chat template is unavailable")

    print("Converting train and validation splits...")
    convert_split("train", tokenizer, system_prompt)
    convert_split("validation", tokenizer, system_prompt)

    print("\nQWEN SFT SPLIT CONVERSION COMPLETED")


if __name__ == "__main__":
    main()
