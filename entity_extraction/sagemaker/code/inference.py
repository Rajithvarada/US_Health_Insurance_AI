import json
import logging
import re
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel


# ============================================================
# CONFIGURATION
# ============================================================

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

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

logger = logging.getLogger(__name__)


# ============================================================
# MODEL LOADING
# ============================================================

def model_fn(model_dir):
    model_dir = Path(model_dir)

    base_path = model_dir / "base_model"
    adapter_path = model_dir / "adapter"
    prompt_path = model_dir / "config" / "system_prompt.txt"

    for path in (base_path, adapter_path, prompt_path):
        if not path.exists():
            raise FileNotFoundError(
                f"Required deployment path not found: {path}"
            )

    logger.info("Loading tokenizer.")

    tokenizer = AutoTokenizer.from_pretrained(
        str(base_path),
        local_files_only=True,
        trust_remote_code=True,
    )

    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    tokenizer.padding_side = "left"

    logger.info("Loading BF16 Qwen base model.")

    base_model = AutoModelForCausalLM.from_pretrained(
        str(base_path),
        torch_dtype=torch.bfloat16,
        device_map="auto",
        low_cpu_mem_usage=True,
        trust_remote_code=True,
        local_files_only=True,
    )

    logger.info("Loading trained LoRA adapter.")

    model = PeftModel.from_pretrained(
        base_model,
        str(adapter_path),
        is_trainable=False,
        local_files_only=True,
    )

    model.eval()
    model.config.use_cache = True

    system_prompt = prompt_path.read_text(
        encoding="utf-8"
    ).strip()

    if not system_prompt:
        raise ValueError("System prompt file is empty.")

    logger.info("Model, adapter and system prompt loaded successfully.")

    return {
        "model": model,
        "tokenizer": tokenizer,
        "system_prompt": system_prompt,
    }


# ============================================================
# INPUT HANDLING
# ============================================================

def input_fn(request_body, content_type):
    if content_type == "application/json":
        if isinstance(request_body, bytes):
            request_body = request_body.decode("utf-8")

        payload = json.loads(request_body)

        if isinstance(payload, str):
            source_text = payload
        elif isinstance(payload, dict):
            source_text = payload.get(
                "source_text",
                payload.get("text"),
            )
        else:
            raise ValueError(
                "JSON input must be a string or an object."
            )

    elif content_type == "text/plain":
        if isinstance(request_body, bytes):
            source_text = request_body.decode("utf-8")
        else:
            source_text = request_body

    else:
        raise ValueError(
            f"Unsupported content type: {content_type}"
        )

    if not isinstance(source_text, str):
        raise TypeError(
            "Input filing text must be a string."
        )

    source_text = source_text.strip()

    if not source_text:
        raise ValueError(
            "Input filing text cannot be empty."
        )

    return source_text


# ============================================================
# PROMPT PREPARATION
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
# JSON PARSING AND SCHEMA VALIDATION
# ============================================================

def parse_prediction(raw_output):
    cleaned = raw_output.strip()

    cleaned = re.sub(
        r"^```(?:json)?\s*",
        "",
        cleaned,
        flags=re.IGNORECASE,
    )
    cleaned = re.sub(r"\s*```$", "", cleaned)

    try:
        parsed = json.loads(cleaned)
    except json.JSONDecodeError:
        decoder = json.JSONDecoder()
        start = cleaned.find("{")

        if start == -1:
            raise ValueError("No JSON object found in model output.")

        parsed, _ = decoder.raw_decode(cleaned[start:])

    if not isinstance(parsed, dict):
        raise ValueError("JSON root must be an object.")

    return parsed


def validate_schema(parsed):
    expected = set(FIELDS)
    received = set(parsed.keys())

    missing = sorted(expected - received)
    extra = sorted(received - expected)

    if missing or extra:
        raise ValueError(
            f"Schema mismatch. Missing: {missing}; Extra: {extra}"
        )

    invalid_types = [
        field
        for field in FIELDS
        if not isinstance(parsed[field], str)
    ]

    if invalid_types:
        raise ValueError(
            f"Non-string values in fields: {invalid_types}"
        )

    return {
        field: parsed[field].strip()
        for field in FIELDS
    }


# ============================================================
# INFERENCE
# ============================================================

def predict_fn(source_text, model_bundle):
    model = model_bundle["model"]
    tokenizer = model_bundle["tokenizer"]
    system_prompt = model_bundle["system_prompt"]

    try:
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

        parsed = parse_prediction(raw_output)
        entities = validate_schema(parsed)

        logger.info(
            "Extraction successful | input_tokens=%s | output_tokens=%s",
            input_length,
            len(generated_ids),
        )

        return {
            "success": True,
            "error_type": None,
            "error": None,
            "entities": entities,
            "input_tokens": input_length,
            "output_tokens": len(generated_ids),
        }

    except (TypeError, ValueError) as exc:
        logger.warning("Inference validation error: %s", exc)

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
# OUTPUT HANDLING
# ============================================================

def output_fn(prediction, accept):
    if accept not in ("application/json", "*/*"):
        raise ValueError(
            f"Unsupported accept type: {accept}"
        )

    return (
        json.dumps(
            prediction,
            ensure_ascii=False,
        ),
        "application/json",
    )
