# US Health Insurance Entity Extraction

An educational AI project that uses a fine-tuned Qwen2.5-1.5B-Instruct model with QLoRA to extract structured entities from US health insurance filing documents.

## Project Highlights

- Extracts 13 defined fields into structured JSON.
- Dataset standardized from 5,000 raw records to 4,925 records.
- Leakage-safe dataset split: 3,340 training, 835 validation, and 750 test records.
- Fine-tuned using QLoRA with 4-bit NF4 quantization.
- Local inference and Gradio application tested.
- AWS SageMaker real-time deployment tested and subsequently torn down.

## Evaluation Results

Evaluation was performed on 750 held-out test records.

| Metric | Result |
|---|---:|
| Precision | 95.58% |
| Recall | 97.90% |
| Entity-level F1 | 96.72% |
| Exact-match accuracy | 54.13% |
| Entity-level accuracy | 95.31% |
| Invalid JSON rate | 0.00% |

Precision, recall, and F1 use strict entity-level exact string matching. Exact-match accuracy requires all 13 fields in a record to match.

## Model Configuration

- Base model: Qwen/Qwen2.5-1.5B-Instruct
- Fine-tuning: QLoRA
- Quantization: 4-bit NF4 with double quantization
- LoRA rank: 8
- LoRA alpha: 16
- Training epochs: 2
- Learning rate: 0.0001
- Maximum sequence length: 1,024 tokens

## Project Structure

- `entity_extraction/` – Main project source code, configuration, documentation, and SageMaker deployment code.
- `entity_extraction/src/` – Dataset preparation, training, evaluation, and inference scripts.
- `entity_extraction/configs/` – Model and extraction configuration.
- `entity_extraction/docs/` – Project documentation and reports.
- `entity_extraction/sagemaker/` – SageMaker inference and deployment-related files.

See [Entity Extraction Project Documentation](entity_extraction/README.md) for detailed setup, usage, evaluation, and deployment information.

## AWS Deployment Status

The model was deployed and tested using Amazon SageMaker in `ap-southeast-2`. A real-time inference request was successful. The endpoint was deleted after testing to avoid ongoing GPU hosting charges.

**There is currently no active SageMaker inference endpoint.**

## Limitations

- Model predictions can contain extraction errors.
- Exact-match accuracy is lower than entity-level F1 because every field must match for a complete record.
- Production-scale throughput, reliability, and cost have not been established.
- Human review is recommended before consequential insurance or regulatory decisions.

## Dataset and Model Availability

The public repository does not include the original datasets, base model weights, fine-tuned adapter weights, or training checkpoints. These artifacts must be obtained separately before running the training or inference workflows.

## Technology Stack

Python 3.10, PyTorch, Hugging Face Transformers, PEFT, TRL, Datasets, BitsAndBytes, Accelerate, Gradio, and AWS SageMaker.

## Responsible Use

This project is intended for educational and demonstration purposes. It is not a substitute for professional insurance, legal, or regulatory review.
