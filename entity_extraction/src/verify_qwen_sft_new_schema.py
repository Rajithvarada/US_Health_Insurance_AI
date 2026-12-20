
import json
from pathlib import Path
from transformers import AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]

PROMPT_FILE = ROOT / "configs" / "qwen_new_schema_approval_prompt.txt"
TRAIN_SOURCE = ROOT / "data" / "splits" / "train.jsonl"
VAL_SOURCE = ROOT / "data" / "splits" / "validation.jsonl"

OUTPUT_DIR = ROOT / "data" / "processed" / "qwen_new_schema"
TRAIN_OUTPUT = OUTPUT_DIR / "train.jsonl"
VAL_OUTPUT = OUTPUT_DIR / "validation.jsonl"

MODEL_NAME = "Qwen/Qwen2.5-1.5B-Instruct"
MAX_LENGTH = 1024

EXPECTED_KEYS = [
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
]


def load_jsonl(path):
    records = []
    with path.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, 1):
            if not line.strip():
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise ValueError(
                    f"Invalid JSON: {path}, line {line_number}: {exc}"
                )
    return records


def verify_split(name, source_path, output_path, prompt, tokenizer):
    print(f"\nChecking {name}...")

    source_records = load_jsonl(source_path)
    output_records = load_jsonl(output_path)

    assert len(source_records) == len(output_records), (
        f"{name}: record count mismatch"
    )

    source_by_id = {row["id"]: row for row in source_records}
    output_by_id = {row["id"]: row for row in output_records}

    assert len(source_by_id) == len(source_records), (
        f"{name}: duplicate source IDs"
    )
    assert len(output_by_id) == len(output_records), (
        f"{name}: duplicate output IDs"
    )
    assert set(source_by_id) == set(output_by_id), (
        f"{name}: source/output ID mismatch"
    )

    token_lengths = []
    errors = []

    for record_id, source in source_by_id.items():
        output = output_by_id[record_id]
        formatted_text = output.get("text", "")

        if not formatted_text:
            errors.append(f"{record_id}: missing formatted text")
            continue

        if set(source["entities"].keys()) != set(EXPECTED_KEYS):
            errors.append(f"{record_id}: source schema mismatch")
            continue

        if not all(isinstance(v, str) for v in source["entities"].values()):
            errors.append(f"{record_id}: source entity value is not string")
            continue

        if not formatted_text.startswith(
            "<|im_start|>system\n" + prompt
        ):
            errors.append(f"{record_id}: system prompt mismatch")
            continue

        try:
            user_part = formatted_text.split(
                "<|im_start|>user\n", 1
            )[1].split("<|im_end|>", 1)[0]

            assistant_part = formatted_text.split(
                "<|im_start|>assistant\n", 1
            )[1].split("<|im_end|>", 1)[0]

            extracted = json.loads(assistant_part)

        except (IndexError, json.JSONDecodeError):
            errors.append(f"{record_id}: chat format or JSON invalid")
            continue

        if user_part != source["text"]:
            errors.append(f"{record_id}: source text mismatch")

        if extracted != source["entities"]:
            errors.append(f"{record_id}: annotation mismatch")

        if set(extracted.keys()) != set(EXPECTED_KEYS):
            errors.append(f"{record_id}: output schema mismatch")

        token_count = len(
            tokenizer.encode(formatted_text, add_special_tokens=False)
        )
        token_lengths.append(token_count)

        if token_count > MAX_LENGTH:
            errors.append(
                f"{record_id}: {token_count} tokens exceeds {MAX_LENGTH}"
            )

    print(f"Source records: {len(source_records)}")
    print(f"Output records: {len(output_records)}")
    print(f"Unique IDs: {len(output_by_id)}")
    print(f"Verification errors: {len(errors)}")

    if token_lengths:
        print(f"Minimum tokens: {min(token_lengths)}")
        print(f"Maximum tokens: {max(token_lengths)}")
        print(f"Average tokens: {sum(token_lengths) / len(token_lengths):.2f}")

    for error in errors[:20]:
        print("ERROR:", error)

    assert not errors, f"{name} verification FAILED"

    print(f"{name}: PASS")


def main():
    print("Loading approved prompt...")
    prompt = PROMPT_FILE.read_text(encoding="utf-8")

    print("Loading Qwen tokenizer...")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)

    verify_split(
        "TRAIN",
        TRAIN_SOURCE,
        TRAIN_OUTPUT,
        prompt,
        tokenizer,
    )

    verify_split(
        "VALIDATION",
        VAL_SOURCE,
        VAL_OUTPUT,
        prompt,
        tokenizer,
    )

    train_ids = {
        row["id"] for row in load_jsonl(TRAIN_SOURCE)
    }
    val_ids = {
        row["id"] for row in load_jsonl(VAL_SOURCE)
    }

    overlap = train_ids.intersection(val_ids)
    print(f"\nTrain-validation ID overlap: {len(overlap)}")
    assert not overlap, "Train-validation overlap detected"

    print("\nTEST SPLIT: NOT ACCESSED")
    print("\nALL QWEN SFT VERIFICATION CHECKS PASSED")


if __name__ == "__main__":
    main()
