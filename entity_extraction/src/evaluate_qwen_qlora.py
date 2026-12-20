
import argparse
import csv
import json
import re
import time
from pathlib import Path

import torch
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    BitsAndBytesConfig,
)
from peft import PeftModel


# ============================================================
# PATHS AND CONFIGURATION
# ============================================================

ROOT = Path(__file__).resolve().parents[2]
ENTITY_ROOT = ROOT / "entity_extraction"

MODEL_PATH = ENTITY_ROOT / "models" / "Qwen2.5-1.5B-Instruct"
ADAPTER_PATH = ENTITY_ROOT / "outputs" / "qwen_qlora_day7_final"

TRAIN_FILE = (
    ENTITY_ROOT / "data" / "processed"
    / "entity_dataset_qwen_sft_train.jsonl"
)
TEST_FILE = ENTITY_ROOT / "data" / "splits" / "test.jsonl"

OUTPUT_DIR = ENTITY_ROOT / "outputs" / "day9_evaluation"

PROGRESS_FILE = OUTPUT_DIR / "evaluation_progress.jsonl"
PREDICTIONS_FILE = OUTPUT_DIR / "sample_predictions.jsonl"
METRICS_FILE = OUTPUT_DIR / "evaluation_metrics.csv"
REPORT_FILE = OUTPUT_DIR / "evaluation_report.md"

MAX_NEW_TOKENS = 256
MAX_INPUT_LENGTH = 1024

FIELDS = [
    "carrier",
    "disposition_date",
    "filing_id",
    "filing_status",
    "filing_type",
    "jurisdiction",
    "product",
    "product_type",
    "requested_effective_date",
    "state_tracking_number",
    "sub_toi_code",
    "submission_date",
    "toi_code",
]


# ============================================================
# HELPERS
# ============================================================

def load_jsonl(path):
    records = []

    with open(path, "r", encoding="utf-8-sig") as f:
        for line_number, line in enumerate(f, start=1):
            if not line.strip():
                continue

            try:
                records.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise ValueError(
                    f"Invalid JSON in {path}, line {line_number}: {exc}"
                )

    return records


def extract_system_prompt(train_record):
    text = train_record["text"]

    match = re.search(
        r"<\|im_start\|>system\n(.*?)<\|im_end\|>",
        text,
        flags=re.DOTALL,
    )

    if not match:
        raise ValueError(
            "Could not extract system prompt from training JSONL."
        )

    return match.group(1)


def parse_prediction(raw_text):
    try:
        parsed = json.loads(raw_text)

        if not isinstance(parsed, dict):
            return None, "JSON root is not an object"

        return parsed, None

    except (json.JSONDecodeError, TypeError) as exc:
        return None, str(exc)


def safe_value(value):
    if value is None:
        return ""

    if isinstance(value, str):
        return value.strip()

    return str(value).strip()


def validate_environment():
    required_paths = [
        MODEL_PATH,
        ADAPTER_PATH,
        TRAIN_FILE,
        TEST_FILE,
    ]

    for path in required_paths:
        if not path.exists():
            raise FileNotFoundError(f"Required path not found: {path}")

    print("Model directory: PASS")
    print("Adapter directory: PASS")
    print("Training file: PASS")
    print("Test file: PASS")


def validate_datasets():
    print("\n--- LOADING TRAINING PROMPT ---")

    train_records = load_jsonl(TRAIN_FILE)

    if not train_records:
        raise ValueError("Training dataset is empty.")

    system_prompt = extract_system_prompt(train_records[0])

    del train_records

    print("System prompt extraction: PASS")

    print("\n--- LOADING TEST DATASET ---")

    test_records = load_jsonl(TEST_FILE)

    if len(test_records) != 750:
        raise ValueError(
            f"Expected 750 test records, found {len(test_records)}"
        )

    seen_ids = set()

    for record in test_records:
        record_id = record.get("id")

        if not record_id or record_id in seen_ids:
            raise ValueError(f"Missing or duplicate test ID: {record_id}")

        seen_ids.add(record_id)

        if not isinstance(record.get("text"), str):
            raise ValueError(f"Invalid source text: {record_id}")

        if not isinstance(record.get("entities"), dict):
            raise ValueError(
                f"Invalid ground truth structure: {record_id}"
            )

        if set(record["entities"].keys()) != set(FIELDS):
            raise ValueError(
                f"Entity field mismatch: {record_id}"
            )

        if not all(
            isinstance(value, str)
            for value in record["entities"].values()
        ):
            raise ValueError(
                f"Non-string ground truth value: {record_id}"
            )

    print("Test records:", len(test_records))
    print("Ground truth fields:", len(FIELDS))
    print("Ground truth validation: PASS")

    return system_prompt, test_records


# ============================================================
# MODEL LOADING
# ============================================================

def load_model():
    print("\n--- LOADING TOKENIZER ---")

    tokenizer = AutoTokenizer.from_pretrained(
        str(MODEL_PATH),
        local_files_only=True,
        trust_remote_code=True,
    )

    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    tokenizer.padding_side = "left"

    print("Tokenizer loaded.")
    print("Vocabulary:", len(tokenizer))

    print("\n--- CONFIGURING 4-BIT QUANTIZATION ---")

    quant_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_use_double_quant=True,
        bnb_4bit_compute_dtype=torch.float16,
    )

    print("\n--- LOADING BASE MODEL ---")

    base_model = AutoModelForCausalLM.from_pretrained(
        str(MODEL_PATH),
        quantization_config=quant_config,
        device_map="auto",
        max_memory={
            0: "3GiB",
            "cpu": "6GiB",
        },
        low_cpu_mem_usage=True,
        dtype=torch.float16,
        trust_remote_code=True,
        local_files_only=True,
    )

    print("Base model loaded.")

    print("\n--- LOADING TRAINED LORA ADAPTER ---")

    model = PeftModel.from_pretrained(
        base_model,
        str(ADAPTER_PATH),
        is_trainable=False,
        local_files_only=True,
    )

    model.eval()
    model.config.use_cache = True

    print("Adapter loaded successfully.")
    print(
        "Model device:",
        model.get_input_embeddings().weight.device,
    )

    return model, tokenizer


# ============================================================
# INFERENCE
# ============================================================

def generate_prediction(model, tokenizer, system_prompt, source_text):

    messages = [
        {
            "role": "system",
            "content": system_prompt,
        },
        {
            "role": "user",
            "content": source_text,
        },
    ]

    prompt = tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True,
    )

    inputs = tokenizer(
        prompt,
        return_tensors="pt",
        truncation=False,
        add_special_tokens=False,
    )

    input_length = inputs["input_ids"].shape[1]

    if input_length > MAX_INPUT_LENGTH:
        raise ValueError(
            f"Input length {input_length} exceeds "
            f"training max_length {MAX_INPUT_LENGTH}."
        )

    input_device = model.get_input_embeddings().weight.device

    inputs = {
        key: value.to(input_device)
        for key, value in inputs.items()
    }

    with torch.inference_mode():
        output_ids = model.generate(
            **inputs,
            max_new_tokens=MAX_NEW_TOKENS,
            do_sample=False,
            num_beams=1,
            use_cache=True,
            pad_token_id=tokenizer.pad_token_id,
            eos_token_id=tokenizer.eos_token_id,
        )

    generated_ids = output_ids[0][input_length:]

    raw_output = tokenizer.decode(
        generated_ids,
        skip_special_tokens=True,
    ).strip()

    return raw_output, input_length, len(generated_ids)


def evaluate_one_record(model, tokenizer, system_prompt, record):

    inference_start = time.perf_counter()

    raw_output, input_length, output_tokens = generate_prediction(
        model,
        tokenizer,
        system_prompt,
        record["text"],
    )

    if torch.cuda.is_available():
        torch.cuda.synchronize()

    inference_seconds = time.perf_counter() - inference_start

    parsed, parse_error = parse_prediction(raw_output)
    json_valid = parsed is not None

    if parsed is None:
        parsed = {}

    prediction = {
        field: safe_value(parsed.get(field, ""))
        for field in FIELDS
    }

    return {
        "id": record["id"],
        "ground_truth": record["entities"],
        "prediction": prediction,
        "raw_output": raw_output,
        "json_valid": json_valid,
        "parse_error": parse_error or "",
        "input_tokens": input_length,
        "output_tokens": output_tokens,
        "inference_seconds": round(inference_seconds, 3),
    }


# ============================================================
# CHECKPOINT / RESUME
# ============================================================

def load_progress(test_records, resume):
    if not resume:
        if PROGRESS_FILE.exists():
            PROGRESS_FILE.unlink()

        return []

    if not PROGRESS_FILE.exists():
        print("No previous checkpoint found. Starting fresh.")
        return []

    results = load_jsonl(PROGRESS_FILE)

    test_by_id = {
        record["id"]: record
        for record in test_records
    }

    seen_ids = set()

    for item in results:
        record_id = item.get("id")

        if record_id not in test_by_id:
            raise ValueError(
                f"Checkpoint contains unknown test ID: {record_id}"
            )

        if record_id in seen_ids:
            raise ValueError(
                f"Duplicate ID in checkpoint: {record_id}"
            )

        if item.get("ground_truth") != test_by_id[record_id]["entities"]:
            raise ValueError(
                f"Checkpoint ground truth mismatch: {record_id}"
            )

        seen_ids.add(record_id)

    print("Checkpoint records loaded:", len(results))

    return results


def append_progress(item):
    with open(PROGRESS_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(item, ensure_ascii=False) + "\n")
        f.flush()


def save_predictions(results):
    with open(PREDICTIONS_FILE, "w", encoding="utf-8") as f:
        for item in results:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")


# ============================================================
# METRICS
# ============================================================

def calculate_metrics(results):

    total_records = len(results)
    total_fields = total_records * len(FIELDS)

    tp = fp = fn = tn = 0
    exact_records = 0
    exact_fields = 0

    invalid_json = 0
    missing_predictions = 0
    hallucinated_predictions = 0
    nonempty_predictions = 0
    nonempty_ground_truth = 0

    field_counts = {
        field: {
            "tp": 0,
            "fp": 0,
            "fn": 0,
            "tn": 0,
            "exact": 0,
            "total": 0,
            "missing": 0,
            "hallucinated": 0,
            "gt_nonempty": 0,
            "pred_nonempty": 0,
        }
        for field in FIELDS
    }

    for item in results:

        if not item["json_valid"]:
            invalid_json += 1

        record_exact = True

        for field in FIELDS:

            gt = safe_value(item["ground_truth"].get(field, ""))
            pred = safe_value(item["prediction"].get(field, ""))

            correct = gt == pred

            stats = field_counts[field]
            stats["total"] += 1

            if correct:
                exact_fields += 1
                stats["exact"] += 1
            else:
                record_exact = False

            if gt:
                nonempty_ground_truth += 1
                stats["gt_nonempty"] += 1

            if pred:
                nonempty_predictions += 1
                stats["pred_nonempty"] += 1

            if gt and pred and gt == pred:
                tp += 1
                stats["tp"] += 1

            elif pred and pred != gt:
                fp += 1
                stats["fp"] += 1
                hallucinated_predictions += 1
                stats["hallucinated"] += 1

            elif gt and not pred:
                fn += 1
                stats["fn"] += 1
                missing_predictions += 1
                stats["missing"] += 1

            else:
                tn += 1
                stats["tn"] += 1

        if record_exact:
            exact_records += 1

    def divide(a, b):
        return a / b if b else 0.0

    precision = divide(tp, tp + fp)
    recall = divide(tp, tp + fn)

    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall
        else 0.0
    )

    aggregate = {
        "metric": "overall",
        "records": total_records,
        "fields": total_fields,
        "precision": precision,
        "recall": recall,
        "f1_score": f1,
        "exact_match_accuracy": divide(
            exact_records, total_records
        ),
        "entity_level_accuracy": divide(
            exact_fields, total_fields
        ),
        "invalid_json_rate": divide(
            invalid_json, total_records
        ),
        "missing_field_rate": divide(
            missing_predictions, nonempty_ground_truth
        ),
        "hallucination_rate": divide(
            hallucinated_predictions, nonempty_predictions
        ),
        "invalid_json_count": invalid_json,
        "missing_field_count": missing_predictions,
        "hallucination_count": hallucinated_predictions,
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "tn": tn,
    }

    per_field = []

    for field, stats in field_counts.items():

        p = divide(stats["tp"], stats["tp"] + stats["fp"])
        r = divide(stats["tp"], stats["tp"] + stats["fn"])

        field_f1 = (
            2 * p * r / (p + r)
            if p + r
            else 0.0
        )

        per_field.append({
            "metric": field,
            "records": total_records,
            "fields": stats["total"],
            "precision": p,
            "recall": r,
            "f1_score": field_f1,
            "exact_match_accuracy": divide(
                stats["exact"], stats["total"]
            ),
            "entity_level_accuracy": divide(
                stats["exact"], stats["total"]
            ),
            "invalid_json_rate": divide(
                invalid_json, total_records
            ),
            "missing_field_rate": divide(
                stats["missing"], stats["gt_nonempty"]
            ),
            "hallucination_rate": divide(
                stats["hallucinated"], stats["pred_nonempty"]
            ),
            "invalid_json_count": invalid_json,
            "missing_field_count": stats["missing"],
            "hallucination_count": stats["hallucinated"],
            "tp": stats["tp"],
            "fp": stats["fp"],
            "fn": stats["fn"],
            "tn": stats["tn"],
        })

    return aggregate, per_field


# ============================================================
# OUTPUT REPORT
# ============================================================

def save_final_outputs(results, start_time):

    aggregate, per_field = calculate_metrics(results)

    columns = list(aggregate.keys())

    with open(
        METRICS_FILE,
        "w",
        newline="",
        encoding="utf-8-sig",
    ) as f:

        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        writer.writerow(aggregate)

        for row in per_field:
            writer.writerow(row)

    def pct(value):
        return f"{value * 100:.2f}%"

    report = [
        "# Qwen QLoRA – Day 9 Evaluation Report",
        "",
        "## Evaluation setup",
        "",
        f"- Base model: `{MODEL_PATH.name}`",
        f"- Adapter: `{ADAPTER_PATH}`",
        f"- Test records: {len(results)}",
        f"- Entity fields: {len(FIELDS)}",
        "- Evaluation split: held-out test dataset",
        "- Decoding: greedy (`do_sample=False`)",
        "- Comparison: strict string equality",
        "",
        "## Overall metrics",
        "",
        "| Metric | Result |",
        "|---|---:|",
        f"| Precision | {pct(aggregate['precision'])} |",
        f"| Recall | {pct(aggregate['recall'])} |",
        f"| F1-score | {pct(aggregate['f1_score'])} |",
        f"| Exact match accuracy | {pct(aggregate['exact_match_accuracy'])} |",
        f"| Entity-level accuracy | {pct(aggregate['entity_level_accuracy'])} |",
        f"| Invalid JSON rate | {pct(aggregate['invalid_json_rate'])} |",
        f"| Missing field rate | {pct(aggregate['missing_field_rate'])} |",
        f"| Hallucination rate | {pct(aggregate['hallucination_rate'])} |",
        "",
        "## Per-field performance",
        "",
        "| Field | Precision | Recall | F1 | Exact accuracy | Missing rate | Hallucination rate |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]

    for row in per_field:
        report.append(
            f"| {row['metric']} "
            f"| {pct(row['precision'])} "
            f"| {pct(row['recall'])} "
            f"| {pct(row['f1_score'])} "
            f"| {pct(row['exact_match_accuracy'])} "
            f"| {pct(row['missing_field_rate'])} "
            f"| {pct(row['hallucination_rate'])} |"
        )

    report.extend([
        "",
        "## Error counts",
        "",
        f"- Invalid JSON outputs: {aggregate['invalid_json_count']}",
        f"- Missing non-empty ground-truth values: {aggregate['missing_field_count']}",
        f"- Incorrect non-empty predictions: {aggregate['hallucination_count']}",
        f"- TP: {aggregate['tp']}",
        f"- FP: {aggregate['fp']}",
        f"- FN: {aggregate['fn']}",
        f"- TN: {aggregate['tn']}",
        "",
        "## Metric definitions and limitations",
        "",
        "- Precision, recall and F1 use strict exact string matches on non-empty values.",
        "- Exact match accuracy is the proportion of records with all 13 fields exactly correct.",
        "- Entity-level accuracy is the proportion of all 13 field slots exactly correct, including empty-value matches.",
        "- Missing field rate measures empty predictions where ground truth is non-empty.",
        "- Hallucination rate is an operational proxy: incorrect non-empty predictions divided by all non-empty predictions. It does not independently establish source-level unsupportedness.",
        "- Invalid JSON outputs are treated as empty predictions for field metrics.",
        "- No semantic normalization or fuzzy matching is applied.",
        "",
        f"- Inference runtime: {(time.time() - start_time) / 60:.2f} minutes",
        "",
    ])

    with open(REPORT_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(report))

    save_predictions(results)

    print("\n" + "=" * 60)
    print("EVALUATION COMPLETED")
    print("=" * 60)

    print("Test records:", aggregate["records"])
    print("Precision:", pct(aggregate["precision"]))
    print("Recall:", pct(aggregate["recall"]))
    print("F1-score:", pct(aggregate["f1_score"]))
    print("Exact match accuracy:", pct(aggregate["exact_match_accuracy"]))
    print("Entity-level accuracy:", pct(aggregate["entity_level_accuracy"]))
    print("Invalid JSON rate:", pct(aggregate["invalid_json_rate"]))
    print("Missing field rate:", pct(aggregate["missing_field_rate"]))
    print("Hallucination rate:", pct(aggregate["hallucination_rate"]))

    print("\nOutput directory:", OUTPUT_DIR)
    print("Predictions:", PREDICTIONS_FILE)
    print("Metrics:", METRICS_FILE)
    print("Report:", REPORT_FILE)


# ============================================================
# MAIN
# ============================================================

def main():

    parser = argparse.ArgumentParser(
        description="Qwen QLoRA Day 9 evaluation"
    )

    parser.add_argument(
        "--preflight-only",
        action="store_true",
        help="Validate files and datasets without loading the model.",
    )

    parser.add_argument(
        "--smoke-test",
        action="store_true",
        help="Run inference on only the first test record.",
    )

    parser.add_argument(
        "--resume",
        action="store_true",
        help="Resume from evaluation_progress.jsonl.",
    )

    args = parser.parse_args()

    if args.preflight_only and (args.smoke_test or args.resume):
        parser.error("--preflight-only cannot be combined with other modes.")

    if args.smoke_test and args.resume:
        parser.error("--smoke-test cannot be combined with --resume.")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("=" * 60)
    print("QWEN QLORA DAY 9 MODEL EVALUATION")
    print("=" * 60)

    validate_environment()

    system_prompt, test_records = validate_datasets()

    if args.preflight_only:
        print("\nPREFLIGHT VALIDATION COMPLETED")
        print("Model loading skipped.")
        print("GPU inference skipped.")
        return

    if args.smoke_test:
        test_records = test_records[:1]
        print("\nSMOKE TEST MODE: 1 RECORD")

    results = []

    if args.resume:
        results = load_progress(test_records, resume=True)
    elif not args.smoke_test:
        results = load_progress(test_records, resume=False)

    completed_ids = {item["id"] for item in results}

    model, tokenizer = load_model()

    start_time = time.time()

    print("\n--- RUNNING TEST INFERENCE ---")

    if args.smoke_test:
        record = test_records[0]

        print("Starting record:", record["id"], flush=True)

        item = evaluate_one_record(
            model,
            tokenizer,
            system_prompt,
            record,
        )

        print("Smoke test completed.")
        print("Record ID:", item["id"])
        print("Input tokens:", item["input_tokens"])
        print("Output tokens:", item["output_tokens"])
        print("Inference seconds:", item["inference_seconds"])
        print("Valid JSON:", item["json_valid"])
        print("Prediction:", item["raw_output"])

        return

    total = len(test_records)

    for index, record in enumerate(test_records, start=1):

        if record["id"] in completed_ids:
            continue

        print(
            f"\nStarting {index}/{total} | ID: {record['id']}",
            flush=True,
        )

        item = evaluate_one_record(
            model,
            tokenizer,
            system_prompt,
            record,
        )

        append_progress(item)
        results.append(item)

        elapsed = time.time() - start_time

        print(
            f"Completed {index}/{total} "
            f"| Inference: {item['inference_seconds']:.1f}s "
            f"| Output tokens: {item['output_tokens']} "
            f"| JSON valid: {item['json_valid']} "
            f"| Elapsed: {elapsed / 60:.1f} min",
            flush=True,
        )

    if len(results) != len(test_records):
        raise RuntimeError(
            f"Evaluation incomplete: {len(results)}/{len(test_records)}"
        )

    results.sort(
        key=lambda item: next(
            i for i, record in enumerate(test_records)
            if record["id"] == item["id"]
        )
    )

    save_final_outputs(results, start_time)


if __name__ == "__main__":
    main()
