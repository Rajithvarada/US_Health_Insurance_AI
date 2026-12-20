
import json
from pathlib import Path
from transformers import AutoTokenizer

ROOT = Path(__file__).resolve().parents[2]

MODEL_ID = "Qwen/Qwen2.5-1.5B-Instruct"

INPUT_FILE = (
    ROOT / "entity_extraction" / "data" / "processed"
    / "entity_dataset_combined.jsonl"
)

PROMPT_FILE = (
    ROOT / "entity_extraction" / "configs"
    / "entity_extraction_system_prompt.txt"
)

OUTPUT_FILE = (
    ROOT / "entity_extraction" / "data" / "processed"
    / "entity_dataset_qwen_sft.jsonl"
)

def main():
    print("Loading extraction instructions...")
    system_prompt = PROMPT_FILE.read_text(
        encoding="utf-8"
    ).strip()

    print("Loading Qwen tokenizer...")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)

    converted_records = []
    record_ids = set()

    print("Converting raw records into Qwen format...")

    with INPUT_FILE.open("r", encoding="utf-8") as infile:
        for line_number, line in enumerate(infile, start=1):
            if not line.strip():
                continue

            row = json.loads(line)

            record_id = row["id"]
            input_text = row["text"].strip()
            expected_output = json.dumps(
                row["entities"],
                ensure_ascii=False
            )

            if not input_text:
                raise ValueError(
                    f"Empty input text at line {line_number}"
                )

            if record_id in record_ids:
                raise ValueError(
                    f"Duplicate record ID: {record_id}"
                )

            record_ids.add(record_id)

            messages = [
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": input_text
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
                "text": formatted_text
            })

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with OUTPUT_FILE.open("w", encoding="utf-8") as outfile:
        for record in converted_records:
            outfile.write(
                json.dumps(record, ensure_ascii=False) + "\n"
            )

    print("\nQWEN SFT DATASET CONVERSION COMPLETED")
    print("Source records:", len(record_ids))
    print("Converted records:", len(converted_records))
    print("Output file:", OUTPUT_FILE)

    if len(record_ids) != len(converted_records):
        raise RuntimeError("Record count mismatch!")

if __name__ == "__main__":
    main()
