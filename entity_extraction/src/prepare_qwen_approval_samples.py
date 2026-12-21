
import json
from pathlib import Path
from transformers import AutoTokenizer

ROOT = Path(__file__).resolve().parents[2]

MODEL_ID = "Qwen/Qwen2.5-1.5B-Instruct"

INPUT_FILE = (
    ROOT / "entity_extraction" / "data" / "splits"
    / "train.jsonl"
)

PROMPT_FILE = (
    ROOT / "entity_extraction" / "configs"
    / "qwen_new_schema_approval_prompt.txt"
)

OUTPUT_FILE = (
    ROOT / "entity_extraction" / "data" / "audit"
    / "day5_qwen_approval_samples.jsonl"
)

SELECTED_IDS = {
    "ENT00080",
    "ENT03577",
    "ENT03480",
    "ENT04769",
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


def main():
    print("Loading proposed NEW-schema prompt...")
    system_prompt = PROMPT_FILE.read_text(
        encoding="utf-8"
    ).strip()

    print("Loading Qwen tokenizer...")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)

    found_records = {}
    print("Reading actual training split...")

    with INPUT_FILE.open(
        "r", encoding="utf-8-sig"
    ) as infile:
        for line_number, line in enumerate(infile, start=1):
            if not line.strip():
                continue

            row = json.loads(line)
            record_id = row["id"]

            if record_id not in SELECTED_IDS:
                continue

            if record_id in found_records:
                raise ValueError(
                    f"Duplicate selected ID: {record_id}"
                )

            entities = row["entities"]

            if set(entities.keys()) != EXPECTED_KEYS:
                raise ValueError(
                    f"Schema mismatch for {record_id}"
                )

            if not all(
                isinstance(value, str)
                for value in entities.values()
            ):
                raise ValueError(
                    f"Non-string entity value: {record_id}"
                )

            if not row["text"].strip():
                raise ValueError(
                    f"Empty source text: {record_id}"
                )

            found_records[record_id] = row

    missing_ids = SELECTED_IDS - set(found_records)

    if missing_ids:
        raise ValueError(
            f"Selected IDs missing from train split: {missing_ids}"
        )

    converted_records = []

    for record_id in [
        "ENT00080",
        "ENT03577",
        "ENT03480",
        "ENT04769",
    ]:
        row = found_records[record_id]

        expected_output = json.dumps(
            row["entities"],
            ensure_ascii=False
        )

        messages = [
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": row["text"]
            },
            {
                "role": "assistant",
                "content": expected_output
            }
        ]

        formatted_text = tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=False
        )

        converted_records.append({
            "id": record_id,
            "text": formatted_text
        })

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with OUTPUT_FILE.open(
        "w", encoding="utf-8"
    ) as outfile:
        for record in converted_records:
            outfile.write(
                json.dumps(
                    record,
                    ensure_ascii=False
                ) + "\n"
            )

    print("\nQWEN APPROVAL SAMPLE CONVERSION COMPLETED")
    print("Selected records:", len(SELECTED_IDS))
    print("Converted records:", len(converted_records))
    print("Schema fields:", len(EXPECTED_KEYS))
    print("Output:", OUTPUT_FILE)


if __name__ == "__main__":
    main()
