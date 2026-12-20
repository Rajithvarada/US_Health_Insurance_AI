
import json
from pathlib import Path

import torch
from datasets import load_dataset
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    BitsAndBytesConfig,
    set_seed,
)
from peft import LoraConfig, prepare_model_for_kbit_training
from trl import SFTConfig, SFTTrainer


# --------------------------------------------------
# PATHS
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[2]
ENTITY_ROOT = ROOT / "entity_extraction"

CONFIG_PATH = ENTITY_ROOT / "configs" / "qwen_qlora_day7_config.json"
MODEL_PATH = ENTITY_ROOT / "models" / "Qwen2.5-1.5B-Instruct"

OUTPUT_DIR = ENTITY_ROOT / "outputs" / "qwen_qlora_smoke_test"


# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():

    print("\n========== QWEN QLORA SMOKE TEST ==========\n")

    if not torch.cuda.is_available():
        raise RuntimeError("CUDA is not available.")

    if not CONFIG_PATH.is_file():
        raise FileNotFoundError(f"Config not found: {CONFIG_PATH}")

    if not MODEL_PATH.is_dir():
        raise FileNotFoundError(f"Local model not found: {MODEL_PATH}")

    if OUTPUT_DIR.exists() and any(OUTPUT_DIR.iterdir()):
        raise FileExistsError(
            f"Smoke-test output folder is not empty: {OUTPUT_DIR}\n"
            "Do not overwrite existing smoke-test results."
        )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # --------------------------------------------------
    # CONFIGURATION
    # --------------------------------------------------

    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        config = json.load(f)

    set_seed(config["seed"])

    print("Model:", config["model_id"])
    print("Local model:", MODEL_PATH)
    print("GPU:", torch.cuda.get_device_name(0))
    print("Smoke-test records: 8")
    print("Optimizer steps: 1")

    # --------------------------------------------------
    # DATASET
    # --------------------------------------------------

    train_file = ROOT / config["train_file"]

    if not train_file.is_file():
        raise FileNotFoundError(f"Training file not found: {train_file}")

    dataset = load_dataset(
        "json",
        data_files={"train": str(train_file)},
    )["train"]

    if len(dataset) < 8:
        raise ValueError("Training dataset has fewer than 8 records.")

    smoke_dataset = dataset.select(range(8))

    if "text" not in smoke_dataset.column_names:
        raise ValueError("Dataset must contain a 'text' column.")

    print("\nDataset loaded:", len(smoke_dataset), "records")

    # --------------------------------------------------
    # TOKENIZER
    # --------------------------------------------------

    tokenizer = AutoTokenizer.from_pretrained(
        str(MODEL_PATH),
        local_files_only=True,
        trust_remote_code=False,
    )

    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    print("Tokenizer loaded.")
    print("Vocabulary size:", len(tokenizer))

    # --------------------------------------------------
    # 4-BIT QUANTIZATION
    # --------------------------------------------------

    compute_dtype = torch.float16

    quant_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type=config["bnb_4bit_quant_type"],
        bnb_4bit_use_double_quant=config["bnb_4bit_use_double_quant"],
        bnb_4bit_compute_dtype=compute_dtype,
    )

    # --------------------------------------------------
    # MODEL
    # --------------------------------------------------

    model = AutoModelForCausalLM.from_pretrained(
        str(MODEL_PATH),
        quantization_config=quant_config,
        device_map="auto",
        max_memory={
            0: config["max_gpu_memory"],
            "cpu": config["max_cpu_memory"],
        },
        local_files_only=True,
        torch_dtype=compute_dtype,
        trust_remote_code=False,
    )

    model.config.use_cache = False

    model = prepare_model_for_kbit_training(
        model,
        use_gradient_checkpointing=True,
    )

    print("4-bit model loaded and prepared.")

    # --------------------------------------------------
    # LORA
    # --------------------------------------------------

    lora_config = LoraConfig(
        r=config["lora_r"],
        lora_alpha=config["lora_alpha"],
        lora_dropout=config["lora_dropout"],
        target_modules=config["target_modules"],
        bias="none",
        task_type="CAUSAL_LM",
    )

    print("LoRA configuration prepared.")

    # --------------------------------------------------
    # TRAINING ARGUMENTS
    # --------------------------------------------------

    training_args = SFTConfig(
        output_dir=str(OUTPUT_DIR),
        max_length=config["max_length"],
        dataset_text_field="text",
        packing=False,

        per_device_train_batch_size=1,
        gradient_accumulation_steps=1,

        max_steps=1,
        num_train_epochs=1,

        learning_rate=config["learning_rate"],
        warmup_steps=0,
        weight_decay=config["weight_decay"],

        fp16=False,
        bf16=True,

        gradient_checkpointing=True,
        gradient_checkpointing_kwargs={
            "use_reentrant": False,
        },

        optim="adamw_torch",

        logging_strategy="steps",
        logging_steps=1,

        eval_strategy="no",
        save_strategy="no",
        load_best_model_at_end=False,

        report_to="none",
        remove_unused_columns=False,

        seed=config["seed"],
        data_seed=config["seed"],
    )

    # --------------------------------------------------
    # TRAINER
    # --------------------------------------------------

    trainer = SFTTrainer(
        model=model,
        args=training_args,
        train_dataset=smoke_dataset,
        processing_class=tokenizer,
        peft_config=lora_config,
    )

    print("\nTrainer initialized successfully.")

    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats()

    print("\nStarting exactly ONE optimizer step...\n")

    # --------------------------------------------------
    # ONE-STEP TRAINING
    # --------------------------------------------------

    train_result = trainer.train()

    # --------------------------------------------------
    # RESULTS
    # --------------------------------------------------

    peak_allocated = (
        torch.cuda.max_memory_allocated() / (1024 ** 3)
    )

    peak_reserved = (
        torch.cuda.max_memory_reserved() / (1024 ** 3)
    )

    results = {
        "model_id": config["model_id"],
        "smoke_test_records": 8,
        "max_steps": 1,
        "global_step": trainer.state.global_step,
        "training_loss": train_result.training_loss,
        "peak_gpu_memory_allocated_gb": round(peak_allocated, 3),
        "peak_gpu_memory_reserved_gb": round(peak_reserved, 3),
        "gpu_name": torch.cuda.get_device_name(0),
        "seed": config["seed"],
        "full_training_started": False,
        "checkpoint_saved": False,
        "adapter_saved": False,
    }

    with open(
        OUTPUT_DIR / "smoke_test_results.json",
        "w",
        encoding="utf-8",
    ) as f:
        json.dump(results, f, indent=4)

    with open(
        OUTPUT_DIR / "smoke_test_log.json",
        "w",
        encoding="utf-8",
    ) as f:
        json.dump(trainer.state.log_history, f, indent=4)

    print("\n========== SMOKE TEST RESULTS ==========")
    print(json.dumps(results, indent=4))

    if trainer.state.global_step != 1:
        raise RuntimeError(
            "Smoke test did not complete exactly one optimizer step."
        )

    print("\nSMOKE TEST PASSED.")
    print("Forward pass: completed")
    print("Backward pass: completed")
    print("Optimizer step: completed")
    print("Main training output: untouched")
    print("No checkpoint or final adapter saved.")
    print("========================================")


if __name__ == "__main__":
    main()
