
import argparse
import json
import math
import random
from pathlib import Path

import torch
from datasets import load_dataset
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    BitsAndBytesConfig,
    TrainerCallback,
    set_seed,
)
from peft import LoraConfig, prepare_model_for_kbit_training
from trl import SFTConfig, SFTTrainer


ROOT = Path(__file__).resolve().parents[2]
ENTITY_ROOT = ROOT / "entity_extraction"


def load_config(config_path):
    with open(config_path, "r", encoding="utf-8-sig") as file:
        return json.load(file)


def validate_jsonl(path, expected_count):
    if not path.exists():
        raise FileNotFoundError(f"Dataset not found: {path}")

    count = 0

    with open(path, "r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            if not line.strip():
                continue

            record = json.loads(line)

            if not isinstance(record, dict):
                raise ValueError(
                    f"Invalid record at line {line_number}"
                )

            if (
                not isinstance(record.get("text"), str)
                or not record["text"].strip()
            ):
                raise ValueError(
                    f"Missing or empty text field at line {line_number}"
                )

            count += 1

    if count != expected_count:
        raise ValueError(
            f"Expected {expected_count} records, found {count}: {path}"
        )

    print(f"Dataset validated: {path.name} ({count} records)")


class GPUMemoryCallback(TrainerCallback):

    def on_log(self, args, state, control, **kwargs):

        if torch.cuda.is_available():
            allocated = (
                torch.cuda.memory_allocated() / (1024 ** 3)
            )

            reserved = (
                torch.cuda.memory_reserved() / (1024 ** 3)
            )

            print(
                f"[GPU MEMORY] Allocated: {allocated:.2f} GB | "
                f"Reserved: {reserved:.2f} GB"
            )


def main():

    parser = argparse.ArgumentParser(
        description="Qwen QLoRA training for Entity Extraction"
    )

    parser.add_argument(
        "--config",
        default=str(
            ENTITY_ROOT / "configs" / "qwen_qlora_day7_config.json"
        ),
    )

    parser.add_argument(
        "--validate-only",
        action="store_true",
        help="Validate configuration and datasets without loading model",
    )

    parser.add_argument(
        "--preflight-only",
        action="store_true",
        help="Initialize model and trainer without starting training",
    )

    args = parser.parse_args()

    if args.validate_only and args.preflight_only:
        parser.error(
            "--validate-only and --preflight-only cannot be used together."
        )

    config_path = Path(args.config).resolve()
    config = load_config(config_path)

    train_path = ROOT / config["train_file"]
    validation_path = ROOT / config["validation_file"]

    # --------------------------------------------------
    # PRECISION CONFIGURATION
    # --------------------------------------------------

    if config["compute_dtype"] != "float16":
        raise ValueError(
            "Expected float16 for 4-bit quantization compute."
        )

    # QLoRA quantization compute dtype remains FP16.
    # Training autocast uses BF16, as verified by smoke test.
    compute_dtype = torch.float16

    config["fp16"] = False
    config["bf16"] = True

    print("\n--- CONFIGURATION ---")
    print(json.dumps(config, indent=2))

    validate_jsonl(train_path, 3340)
    validate_jsonl(validation_path, 835)

    if args.validate_only:
        print("\nVALIDATION ONLY.")
        print("No model loaded.")
        print("No training started.")
        return

    if not torch.cuda.is_available():
        raise RuntimeError("CUDA GPU is not available.")

    if not torch.cuda.is_bf16_supported():
        raise RuntimeError(
            "This GPU/PyTorch setup does not support BF16 training."
        )

    print("\n--- GPU INFORMATION ---")
    print("GPU:", torch.cuda.get_device_name(0))

    print(
        "Total VRAM:",
        round(
            torch.cuda.get_device_properties(0).total_memory
            / (1024 ** 3),
            2,
        ),
        "GB",
    )

    print("4-bit quantization compute: FP16")
    print("Training precision: BF16")
    print("FP16 GradScaler: Disabled")

    # --------------------------------------------------
    # OUTPUT DIRECTORIES
    # --------------------------------------------------

    output_dir = ROOT / config["output_dir"]
    final_dir = ROOT / config["final_adapter_dir"]

    if args.preflight_only:

        trainer_output_dir = (
            ENTITY_ROOT / "outputs" / "qwen_qlora_preflight"
        )

        if (
            trainer_output_dir.exists()
            and any(trainer_output_dir.iterdir())
        ):
            raise FileExistsError(
                "Preflight directory is not empty. "
                f"Refusing to overwrite: {trainer_output_dir}"
            )

        trainer_output_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

        print("\nPREFLIGHT MODE.")
        print("Preflight output:", trainer_output_dir)

    else:

        for directory in [output_dir, final_dir]:

            if directory.exists() and any(directory.iterdir()):
                raise FileExistsError(
                    "Output directory is not empty. "
                    f"Refusing to overwrite: {directory}"
                )

            directory.mkdir(
                parents=True,
                exist_ok=True,
            )

        trainer_output_dir = output_dir

    # --------------------------------------------------
    # RANDOM SEED
    # --------------------------------------------------

    seed = config["seed"]

    random.seed(seed)
    set_seed(seed)

    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)

    # --------------------------------------------------
    # LOCAL MODEL PATH
    # --------------------------------------------------

    model_load_path = str(
        ENTITY_ROOT / "models" / "Qwen2.5-1.5B-Instruct"
    )

    if not Path(model_load_path).is_dir():
        raise FileNotFoundError(
            f"Local model directory not found: {model_load_path}"
        )

    print("\nLocal model:", model_load_path)

    # --------------------------------------------------
    # 4-BIT QUANTIZATION
    # --------------------------------------------------

    quantization_config = BitsAndBytesConfig(
        load_in_4bit=config["load_in_4bit"],
        bnb_4bit_quant_type=config["bnb_4bit_quant_type"],
        bnb_4bit_use_double_quant=config[
            "bnb_4bit_use_double_quant"
        ],
        bnb_4bit_compute_dtype=compute_dtype,
    )

    # --------------------------------------------------
    # TOKENIZER
    # --------------------------------------------------

    print("\n--- LOADING LOCAL TOKENIZER ---")

    tokenizer = AutoTokenizer.from_pretrained(
        model_load_path,
        local_files_only=True,
        trust_remote_code=True,
    )

    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    tokenizer.padding_side = "right"

    print("Tokenizer loaded successfully.")
    print("Vocabulary size:", len(tokenizer))

    # --------------------------------------------------
    # MODEL
    # --------------------------------------------------

    print("\n--- LOADING LOCAL 4-BIT MODEL ---")

    model = AutoModelForCausalLM.from_pretrained(
        model_load_path,
        quantization_config=quantization_config,
        device_map="auto",
        max_memory={
            0: config["max_gpu_memory"],
            "cpu": config["max_cpu_memory"],
        },
        low_cpu_mem_usage=True,
        dtype=compute_dtype,
        trust_remote_code=True,
        local_files_only=True,
    )

    print("4-bit model loaded successfully.")

    model.config.use_cache = False

    model = prepare_model_for_kbit_training(
        model,
        use_gradient_checkpointing=config[
            "gradient_checkpointing"
        ],
    )

    # --------------------------------------------------
    # VERIFY LORA TARGET MODULES
    # --------------------------------------------------

    existing_modules = {
        name.split(".")[-1]
        for name, _ in model.named_modules()
    }

    missing_modules = [
        name
        for name in config["target_modules"]
        if name not in existing_modules
    ]

    if missing_modules:
        raise ValueError(
            f"LoRA target modules not found: {missing_modules}"
        )

    print("LoRA target modules verified.")

    # --------------------------------------------------
    # LORA CONFIGURATION
    # --------------------------------------------------

    lora_config = LoraConfig(
        r=config["lora_r"],
        lora_alpha=config["lora_alpha"],
        lora_dropout=config["lora_dropout"],
        target_modules=config["target_modules"],
        bias="none",
        task_type="CAUSAL_LM",
    )

    # --------------------------------------------------
    # DATASETS
    # --------------------------------------------------

    print("\n--- LOADING DATASETS ---")

    dataset = load_dataset(
        "json",
        data_files={
            "train": str(train_path),
            "validation": str(validation_path),
        },
    )

    train_dataset = dataset["train"]
    validation_dataset = dataset["validation"]

    effective_batch_size = (
        config["per_device_train_batch_size"]
        * config["gradient_accumulation_steps"]
    )

    # Use ceiling to estimate Trainer optimizer steps.
    steps_per_epoch = math.ceil(
        len(train_dataset) / effective_batch_size
    )

    total_steps = (
        steps_per_epoch * config["num_train_epochs"]
    )

    warmup_steps = int(
        total_steps * config["warmup_ratio"]
    )

    print("Training records:", len(train_dataset))
    print("Validation records:", len(validation_dataset))
    print("Effective batch size:", effective_batch_size)
    print("Estimated steps per epoch:", steps_per_epoch)
    print("Estimated training steps:", total_steps)
    print("Estimated warmup steps:", warmup_steps)

    # --------------------------------------------------
    # TRAINING ARGUMENTS
    # --------------------------------------------------

    training_args = SFTConfig(
        output_dir=str(trainer_output_dir),

        num_train_epochs=config["num_train_epochs"],

        per_device_train_batch_size=config[
            "per_device_train_batch_size"
        ],

        per_device_eval_batch_size=config[
            "per_device_eval_batch_size"
        ],

        gradient_accumulation_steps=config[
            "gradient_accumulation_steps"
        ],

        learning_rate=config["learning_rate"],
        warmup_steps=warmup_steps,
        weight_decay=config["weight_decay"],

        logging_steps=config["logging_steps"],

        eval_strategy=config["eval_strategy"],
        save_strategy=config["save_strategy"],
        save_total_limit=config["save_total_limit"],

        load_best_model_at_end=config[
            "load_best_model_at_end"
        ],

        metric_for_best_model=config[
            "metric_for_best_model"
        ],

        greater_is_better=config["greater_is_better"],

        gradient_checkpointing=config[
            "gradient_checkpointing"
        ],

        gradient_checkpointing_kwargs={
            "use_reentrant": False
        },

        # Critical precision fix:
        fp16=False,
        bf16=True,

        optim=config["optim"],

        seed=seed,

        max_length=config["max_length"],
        dataset_text_field="text",
        packing=False,

        report_to="none",
        dataloader_num_workers=0,
        remove_unused_columns=False,
    )

    # --------------------------------------------------
    # TRAINER
    # --------------------------------------------------

    print("\n--- INITIALIZING SFT TRAINER ---")

    trainer = SFTTrainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        eval_dataset=validation_dataset,
        processing_class=tokenizer,
        peft_config=lora_config,
        callbacks=[GPUMemoryCallback()],
    )

    print("SFTTrainer initialized successfully.")

    if torch.cuda.is_available():
        torch.cuda.reset_peak_memory_stats()

    # --------------------------------------------------
    # PREFLIGHT MODE
    # --------------------------------------------------

    if args.preflight_only:

        print("\n--- CHECKING TRAIN DATALOADER ---")

        train_dataloader = trainer.get_train_dataloader()
        first_batch = next(iter(train_dataloader))

        print("Train dataloader initialized.")
        print("First batch keys:", list(first_batch.keys()))

        if "input_ids" in first_batch:
            print(
                "Input batch shape:",
                tuple(first_batch["input_ids"].shape),
            )

        print("\n--- CHECKING VALIDATION DATALOADER ---")

        eval_dataloader = trainer.get_eval_dataloader()

        print("Validation dataloader initialized.")

        print("\n--- PREFLIGHT GPU MEMORY ---")

        print(
            "Allocated:",
            round(
                torch.cuda.memory_allocated() / (1024 ** 3),
                2,
            ),
            "GB",
        )

        print(
            "Reserved:",
            round(
                torch.cuda.memory_reserved() / (1024 ** 3),
                2,
            ),
            "GB",
        )

        print(
            "Peak allocated:",
            round(
                torch.cuda.max_memory_allocated() / (1024 ** 3),
                2,
            ),
            "GB",
        )

        print("\nPREFLIGHT PASSED.")
        print("No training started.")
        print("No adapter or checkpoint saved.")
        return

    # --------------------------------------------------
    # ACTUAL TRAINING
    # --------------------------------------------------

    print("\n--- TRAINING STARTED ---")
    print("Training precision: BF16")
    print("Quantization compute: FP16")
    print("Epochs:", config["num_train_epochs"])

    train_result = trainer.train()

    # --------------------------------------------------
    # FINAL EVALUATION
    # --------------------------------------------------

    print("\n--- FINAL EVALUATION ---")

    evaluation_result = trainer.evaluate()

    # --------------------------------------------------
    # SAVE FINAL ADAPTER
    # --------------------------------------------------

    print("\n--- SAVING FINAL ADAPTER ---")

    trainer.save_model(str(final_dir))
    tokenizer.save_pretrained(str(final_dir))

    peak_memory = None
    peak_reserved_memory = None

    if torch.cuda.is_available():

        peak_memory = (
            torch.cuda.max_memory_allocated() / (1024 ** 3)
        )

        peak_reserved_memory = (
            torch.cuda.max_memory_reserved() / (1024 ** 3)
        )

    # --------------------------------------------------
    # TRAINING LOGS AND CHECKPOINT INFORMATION
    # --------------------------------------------------

    best_checkpoint = trainer.state.best_model_checkpoint
    best_metric = trainer.state.best_metric
    training_logs = trainer.state.log_history

    logs_path = output_dir / "training_logs.json"

    with open(logs_path, "w", encoding="utf-8") as file:
        json.dump(
            training_logs,
            file,
            indent=2,
            default=str,
        )

    config_output_path = output_dir / "training_config.json"

    with open(
        config_output_path,
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(
            config,
            file,
            indent=2,
        )

    # --------------------------------------------------
    # EXPERIMENT RESULTS
    # --------------------------------------------------

    results = {
        "model_id": config["model_id"],
        "local_model_path": model_load_path,

        "training_records": len(train_dataset),
        "validation_records": len(validation_dataset),

        "training_metrics": train_result.metrics,
        "evaluation_metrics": evaluation_result,

        "best_checkpoint": best_checkpoint,
        "best_validation_metric": best_metric,

        "metric_for_best_model": config[
            "metric_for_best_model"
        ],

        "training_logs_file": str(logs_path),
        "training_config_file": str(config_output_path),

        "peak_gpu_memory_allocated_gb": peak_memory,
        "peak_gpu_memory_reserved_gb": peak_reserved_memory,

        "quantization_compute_dtype": "float16",
        "training_precision": "bfloat16",

        "seed": seed,
        "config": config,
    }

    results_path = output_dir / "experiment_results.json"

    with open(
        results_path,
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(
            results,
            file,
            indent=2,
            default=str,
        )

    # --------------------------------------------------
    # FINAL SUMMARY
    # --------------------------------------------------

    print("\n--- TRAINING COMPLETE ---")

    print("Adapter:", final_dir)
    print("Results:", results_path)
    print("Training logs:", logs_path)
    print("Training config:", config_output_path)

    print("Best checkpoint:", best_checkpoint)
    print("Best validation metric:", best_metric)

    print("Peak GPU allocated memory:", peak_memory)
    print("Peak GPU reserved memory:", peak_reserved_memory)


if __name__ == "__main__":
    main()
