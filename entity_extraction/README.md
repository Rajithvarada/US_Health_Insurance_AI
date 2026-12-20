# US Health Insurance Entity Extraction

## 1. Project Overview

This project develops an AI-based entity extraction system for US health insurance filing documents.

The system uses a fine-tuned Qwen2.5-1.5B-Instruct language model to extract structured information from filing text and return it in JSON format.

### Objectives

- Extract important entities from health insurance filing text.
- Generate structured JSON output.
- Maintain a consistent 13-field schema.
- Reduce manual information extraction effort.
- Provide local inference and a Gradio interface.
- Demonstrate cloud deployment using AWS SageMaker.

## 2. Model Configuration

| Parameter | Configuration |
|---|---|
| Base model | Qwen/Qwen2.5-1.5B-Instruct |
| Fine-tuning | QLoRA |
| Quantization | 4-bit NF4 |
| Double quantization | Enabled |
| LoRA rank | 8 |
| LoRA alpha | 16 |
| LoRA dropout | 0.05 |
| Epochs | 2 |
| Learning rate | 0.0001 |
| Maximum sequence length | 1024 |
| GPU | NVIDIA RTX 2050 4GB |

Final adapter directory:

`outputs/qwen_qlora_day7_final`

## 3. Extracted Entity Fields

The model extracts the following 13 fields:

1. `carrier`
2. `jurisdiction`
3. `product`
4. `product_type`
5. `filing_id`
6. `state_tracking_number`
7. `filing_type`
8. `filing_status`
9. `submission_date`
10. `requested_effective_date`
11. `disposition_date`
12. `toi_code`
13. `sub_toi_code`

### Extraction Rules

- All output values must be strings.
- Missing values must be represented by empty strings.
- Extract only information explicitly supported by the source text.
- Do not infer unsupported values.
- Do not infer product type from TOI, market, carrier, jurisdiction, or tracking information.

## 4. Dataset

The project uses a dataset of US health insurance filing records.

| Dataset | Records |
|---|---:|
| Raw dataset | 5,000 |
| Standardized dataset | 4,925 |
| Training | 3,340 |
| Validation | 835 |
| Test | 750 |

### Dataset Preparation

- Raw dataset audit was performed.
- Schema and annotation quality were reviewed.
- Duplicate and data leakage checks were performed.
- SPAN_LIST batch was quarantined and excluded.
- Train, validation, and test split used seed 42.
- Qwen supervised fine-tuning data was prepared and validated.

## 5. Environment and Dependencies

### Development Environment

- Operating System: Windows
- Python: 3.10
- GPU: NVIDIA RTX 2050 4GB
- CUDA-enabled PyTorch environment

### Main Dependencies

- PyTorch
- Transformers
- PEFT
- TRL
- Datasets
- BitsAndBytes
- Accelerate
- Gradio

The Python virtual environment is maintained in the project root as `.venv`.

## 6. Project Structure

```text
US_Health_Insurance_AI/
|
+-- entity_extraction/
|   +-- README.md
|   +-- configs/
|   +-- docs/
|   +-- src/
|   |   +-- inference_qwen_qlora.py
|   |   +-- app_gradio.py
|   +-- models/
|   +-- outputs/
|   |   +-- qwen_qlora_day7_final/
|   |   +-- day9_evaluation/
|   |   +-- day10_error_analysis/
|   |   +-- day11_model_comparison/
|   |   +-- day12_inference/
|   |   +-- day13_application/
|   +-- sagemaker/
|
+-- requirements.txt
+-- README.md
```

Note: Model weights, datasets, generated outputs, and private artifacts are excluded from the public repository.

## 7. Evaluation Results

The fine-tuned model was evaluated on 750 held-out test records.

| Metric | Result |
|---|---:|
| Precision | 95.58% |
| Recall | 97.90% |
| F1 Score | 96.72% |
| Exact Match Accuracy | 54.13% |
| Entity-level Accuracy | 95.31% |
| Invalid JSON Rate | 0.00% |

### Evaluation Notes

- Precision, recall, and F1 are calculated at entity level using strict exact string matching.
- Exact Match Accuracy measures complete records where all 13 fields match.
- Entity-level accuracy includes matching empty-value slots.
- Valid JSON does not guarantee that every extracted entity is correct.
- Predictions should be reviewed against the original filing text.

## 8. Local Inference

Main inference script:

`src/inference_qwen_qlora.py`

The inference module supports:

- Direct filing text input.
- Local text file input.
- Model and adapter loading.
- JSON generation and parsing.
- 13-field schema validation.
- Structured extraction results.
- Inference logging and error handling.

### Example Command

```powershell
python .\entity_extraction\src\inference_qwen_qlora.py --input-file .\entity_extraction\outputs\day12_inference\test_filing.txt
```

Local inference was tested successfully with a valid 13-field response.

## 9. Gradio Application

Main application:

`src/app_gradio.py`

### Launch Instructions

From the project root, activate the Python virtual environment and install the project dependencies:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```
Note: Install a PyTorch version compatible with your system's hardware and CUDA configuration separately before running the application.


Ensure the base model and trained QLoRA adapter are available at:

- `entity_extraction/models/Qwen2.5-1.5B-Instruct`
- `entity_extraction/outputs/qwen_qlora_day7_final`

Start the application:

```powershell
python .\entity_extraction\src\app_gradio.py
```

Open the local interface:

`http://127.0.0.1:7860`

### Interface Features

- Filing text input.
- Sample input loading.
- Entity extraction.
- Extraction status.
- Individual entity outputs.
- Structured JSON output.
- Model response time.
- Downloadable extraction result.

### Application Configuration

- Host: `127.0.0.1`
- Port: `7860`
- Public sharing: Disabled (`share=False`).

### Verification

The local Gradio application was launched and tested successfully with a synthetic filing.

Verified results:

- System prompt loaded successfully.
- Fine-tuned Qwen model and adapter loaded successfully.
- Browser interface rendered successfully.
- Extraction request completed successfully.
- All 13 entity fields returned.
- JSON response reported `success: true`, with no error.
- Response time: approximately 35.93 seconds.
- JSON download link was generated.

The test confirmed successful local inference through the Gradio interface. Performance may vary depending on hardware and input length.

## 10. AWS SageMaker Deployment

The project includes an AWS SageMaker deployment test.

### AWS Configuration

| Parameter | Value |
|---|---|
| Region | ap-southeast-2 |
| Instance type | ml.g6.xlarge |
| SageMaker model | us-health-insurance-qwen-qlora-day14-v3 |
| Endpoint configuration | us-health-insurance-qwen-day14-v3-config |
| Endpoint | us-health-insurance-qwen-day14-v3-endpoint |

### Deployment Verification

- Model artifact uploaded to Amazon S3.
- SageMaker model registered.
- Endpoint successfully reached InService.
- Real-time inference request tested.
- Successful response returned the expected 13-field structure.
- Endpoint deleted after testing to avoid ongoing GPU hosting charges.

**Current status:** No active SageMaker inference endpoint. Model registration, endpoint configuration, and S3 artifact were retained.

## 11. Limitations and Responsible Use

- Extraction predictions may contain errors.
- Product, filing type, filing status, and product type need further improvement.
- JSON validity does not guarantee semantic correctness.
- Production-scale throughput and cost have not been established.
- One CloudWatch error period remains without a confirmed root cause.
- Human review is recommended for consequential filing decisions.
- The system should not independently make insurance filing or regulatory decisions.

## 12. Documentation

Project documentation is maintained in:

`entity_extraction/docs/`

Important documents include:

- Day 1 project audit report.
- Day 2 dataset and annotation quality reports.
- Day 3 schema audit report.
- Day 4 dataset consolidation audit.
- Day 5 duplicate and leakage audit.
- Model selection justification.
- Day 9 evaluation report.
- Day 10 error analysis summary.
- Day 11 Qwen baseline comparison.
- Architecture document.
- Day 16 final documentation report.

The final documentation report is:

`entity_extraction/docs/day_16_final_documentation_report.md`

## 13. Project Status

| Component | Status |
|---|---|
| Raw dataset audit | Completed |
| Dataset standardization | Completed |
| Ground-truth review | Completed |
| Qwen SFT data preparation | Completed |
| QLoRA fine-tuning | Completed |
| Model evaluation | Completed |
| Error analysis | Completed |
| Local CLI inference | Tested successfully |
| Gradio application | Tested successfully |
| AWS SageMaker deployment | Tested successfully |
| AWS endpoint teardown | Completed |
| Project documentation | In progress |

### Final Summary

The US Health Insurance Entity Extraction project demonstrates a complete workflow covering dataset preparation, Qwen model fine-tuning, evaluation, local inference, Gradio application development, and AWS SageMaker deployment testing.

The model and application have been tested, and the documentation records the verified results and remaining limitations.

**Project status:** Core development and deployment testing completed. Further model improvement and production-readiness validation remain future work.

## 14. Dataset and Model Availability

The repository contains source code, configuration files, and documentation. The following artifacts are not included in the public repository:

- Raw, standardized, training, validation, and test dataset files (JSONL).
- Base Qwen model weights.
- Fine-tuned QLoRA adapter weights and training checkpoints.
- Generated evaluation outputs and private project artifacts.

These files are excluded to avoid publishing large model files and private dataset artifacts. Training, evaluation, and local inference scripts require the corresponding files to be made available separately and their paths configured locally.

The repository does not contain the original private dataset or trained model weights.
