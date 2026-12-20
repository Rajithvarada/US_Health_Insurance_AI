import argparse
import json
import logging
import re
import sys
from pathlib import Path

import torch
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    BitsAndBytesConfig,
)
from peft import PeftModel


# ============================================================
# CONFIGURATION
# ============================================================

ROOT = Path(__file__).resolve().parents[2]
ENTITY_ROOT = ROOT / "entity_extraction"

MODEL_PATH = ENTITY_ROOT / "models" / "Qwen2.5-1.5B-Instruct"
ADAPTER_PATH = ENTITY_ROOT / "outputs" / "qwen_qlora_day7_final"
TRAIN_FILE = (
    ENTITY_ROOT / "data" / "processed"
    / "entity_dataset_qwen_sft_train.jsonl"
)

LOG_DIR = ENTITY_ROOT / "outputs" / "day12_inference"
LOG_FILE = LOG_DIR / "inference.log"

MAX_INPUT_LENGTH = 1024
MAX_NEW_TOKENS = 256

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
# LOGGING
# ============================================================

LOG_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    filename=str(LOG_FILE),
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    encoding="utf-8",
)

logger = logging.getLogger(__name__)


# ============================================================
# INPUT VALIDATION
# ============================================================

def validate_input(source_text):
    if not isinstance(source_text, str):
        raise TypeError("Input filing text must be a string.")

    source_text = source_text.strip()

    if not source_text:
        raise ValueError("Input filing text cannot be empty.")

    return source_text


# ============================================================
# SYSTEM PROMPT
# ============================================================

def load_system_prompt():
    if not TRAIN_FILE.exists():
        raise FileNotFoundError(
            f"Training file not found: {TRAIN_FILE}"
        )

    with TRAIN_FILE.open("r", encoding="utf-8-sig") as file:
        for line_number, line in enumerate(file, start=1):
            if not line.strip():
                continue

            try:
                record = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(
                    f"Invalid JSON in training file line "
                    f"{line_number}: {exc}"
                ) from exc

            training_text = record.get("text", "")

            match = re.search(
                r"<\|im_start\|>system\n(.*?)<\|im_end\|>",
                training_text,
                flags=re.DOTALL,
            )

            if match:
                return match.group(1)

    raise ValueError(
        "Could not extract system prompt from training file."
    )


# ============================================================
# MODEL LOADING
# ============================================================

def load_model():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Base model directory not found: {MODEL_PATH}"
        )

    if not ADAPTER_PATH.exists():
        raise FileNotFoundError(
            f"LoRA adapter directory not found: {ADAPTER_PATH}"
        )

    logger.info("Loading tokenizer.")

    tokenizer = AutoTokenizer.from_pretrained(
        str(MODEL_PATH),
        local_files_only=True,
        trust_remote_code=True,
    )

    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    tokenizer.padding_side = "left"

    logger.info("Configuring 4-bit quantization.")

    quant_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_use_double_quant=True,
        bnb_4bit_compute_dtype=torch.float16,
    )

    logger.info("Loading Qwen base model.")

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

    logger.info("Loading trained LoRA adapter.")

    model = PeftModel.from_pretrained(
        base_model,
        str(ADAPTER_PATH),
        is_trainable=False,
        local_files_only=True,
    )

    model.eval()
    model.config.use_cache = True

    logger.info("Model and adapter loaded successfully.")

    return model, tokenizer


# ============================================================
# PROMPT CONSTRUCTION AND TOKENIZATION
# ============================================================

def prepare_inputs(tokenizer, system_prompt, source_text):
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
            f"Input token length {input_length} exceeds "
            f"maximum allowed length {MAX_INPUT_LENGTH}."
        )

    return inputs, input_length


# ============================================================
# MODEL INFERENCE
# ============================================================

def generate_prediction(model, tokenizer, system_prompt, source_text):
    inputs, input_length = prepare_inputs(
        tokenizer,
        system_prompt,
        source_text,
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


# ============================================================
# JSON PARSING
# ============================================================

def parse_prediction(raw_output):
    if not isinstance(raw_output, str):
        return None, "Model output is not a string."

    cleaned = raw_output.strip()

    # Remove optional Markdown JSON fences.
    cleaned = re.sub(
        r"^```(?:json)?\s*",
        "",
        cleaned,
        flags=re.IGNORECASE,
    )
    cleaned = re.sub(r"\s*```$", "", cleaned)

    try:
        parsed = json.loads(cleaned)

        if not isinstance(parsed, dict):
            return None, "JSON root is not an object."

        return parsed, None

    except json.JSONDecodeError:
        # Allow JSON object surrounded by explanatory text.
        decoder = json.JSONDecoder()
        start = cleaned.find("{")

        if start == -1:
            return None, "No JSON object found in model output."

        try:
            parsed, _ = decoder.raw_decode(cleaned[start:])

            if not isinstance(parsed, dict):
                return None, "JSON root is not an object."

            return parsed, None

        except json.JSONDecodeError as exc:
            return None, str(exc)


# ============================================================
# 13-FIELD SCHEMA VALIDATION
# ============================================================

def validate_schema(parsed):
    if not isinstance(parsed, dict):
        return False, None, "Output must be a JSON object."

    expected = set(FIELDS)
    received = set(parsed.keys())

    missing_fields = sorted(expected - received)
    extra_fields = sorted(received - expected)

    if missing_fields or extra_fields:
        errors = []

        if missing_fields:
            errors.append(f"Missing fields: {missing_fields}")

        if extra_fields:
            errors.append(f"Unexpected fields: {extra_fields}")

        return False, None, "; ".join(errors)

    invalid_types = [
        field
        for field in FIELDS
        if not isinstance(parsed[field], str)
    ]

    if invalid_types:
        return (
            False,
            None,
            f"Non-string values found in fields: {invalid_types}",
        )

    structured_output = {
        field: parsed[field].strip()
        for field in FIELDS
    }

    return True, structured_output, None


# ============================================================
# COMPLETE EXTRACTION PIPELINE
# ============================================================

def extract_entities(model, tokenizer, system_prompt, source_text):
    try:
        source_text = validate_input(source_text)

        raw_output, input_tokens, output_tokens = generate_prediction(
            model,
            tokenizer,
            system_prompt,
            source_text,
        )

        parsed, parse_error = parse_prediction(raw_output)

        if parsed is None:
            logger.warning("Invalid JSON output: %s", parse_error)

            return {
                "success": False,
                "error_type": "json_parse_error",
                "error": parse_error,
                "raw_output": raw_output,
                "entities": None,
            }

        valid, entities, schema_error = validate_schema(parsed)

        if not valid:
            logger.warning("Schema validation failed: %s", schema_error)

            return {
                "success": False,
                "error_type": "schema_validation_error",
                "error": schema_error,
                "raw_output": raw_output,
                "entities": None,
            }

        logger.info(
            "Extraction successful | input_tokens=%s | output_tokens=%s",
            input_tokens,
            output_tokens,
        )

        return {
            "success": True,
            "error_type": None,
            "error": None,
            "entities": entities,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
        }

    except (TypeError, ValueError) as exc:
        logger.warning("Input or inference validation error: %s", exc)

        return {
            "success": False,
            "error_type": "validation_or_inference_error",
            "error": str(exc),
            "entities": None,
        }

    except Exception as exc:
        logger.exception("Unexpected inference failure.")

        return {
            "success": False,
            "error_type": "inference_error",
            "error": str(exc),
            "entities": None,
        }


# ============================================================
# COMMAND LINE INTERFACE
# ============================================================

def main():
    parser = argparse.ArgumentParser(
        description="Qwen QLoRA Health Insurance Entity Extraction"
    )

    input_group = parser.add_mutually_exclusive_group(required=True)

    input_group.add_argument(
        "--text",
        type=str,
        help="Filing text to process.",
    )

    input_group.add_argument(
        "--input-file",
        type=str,
        help="UTF-8 text file containing filing text.",
    )

    args = parser.parse_args()

    try:
        if args.input_file:
            input_path = Path(args.input_file)

            if not input_path.is_file():
                raise FileNotFoundError(
                    f"Input file not found: {input_path}"
                )

            source_text = input_path.read_text(encoding="utf-8-sig")
        else:
            source_text = args.text

        source_text = validate_input(source_text)

        system_prompt = load_system_prompt()
        model, tokenizer = load_model()

        result = extract_entities(
            model,
            tokenizer,
            system_prompt,
            source_text,
        )

        print(json.dumps(result, indent=2, ensure_ascii=False))

        if not result["success"]:
            sys.exit(1)

    except Exception as exc:
        logger.exception("Pipeline startup failed.")

        print(
            json.dumps(
                {
                    "success": False,
                    "error_type": "startup_error",
                    "error": str(exc),
                    "entities": None,
                },
                indent=2,
            )
        )

        sys.exit(1)


if __name__ == "__main__":
    main()
