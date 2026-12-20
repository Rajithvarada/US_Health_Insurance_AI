# US Health Insurance Entity Extraction – Project Progress

## Project Overview

An educational AI project that fine-tunes Qwen2.5-1.5B-Instruct using QLoRA to extract 13 structured entities from US health insurance filing documents.

## Progress Summary

### Days 1–7: Dataset Preparation and Training Setup
- Audited and curated the raw dataset containing 5,000 records.
- Standardized 4,925 records; excluded 75 SPAN_LIST records.
- Created leakage-safe train, validation, and test splits:
  - Train: 3,340
  - Validation: 835
  - Test: 750
- Used seed 42 for dataset splitting.
- Prepared Qwen supervised fine-tuning datasets.
- Validated tokenization, chat template, EOS handling, and sequence lengths.
- Prepared QLoRA configuration for Qwen2.5-1.5B-Instruct.
- Completed GPU and training dry-run checks.

### Day 8: QLoRA Fine-tuning
- Completed QLoRA fine-tuning.
- Training loss: 0.2563.
- Validation loss: 0.1489.
- Validation mean token accuracy: 96.06%.
- Peak GPU allocated memory: approximately 2.77 GB.
- Fine-tuned adapter generated successfully.

### Day 9: Model Evaluation
- Evaluated the model on 750 held-out test records.
- Precision: 95.58%.
- Recall: 97.90%.
- Entity-level F1: 96.72%.
- Exact-match accuracy: 54.13%.
- Entity-level accuracy: 95.31%.
- Invalid JSON rate: 0.00%.
- Identified extraction errors and areas requiring improvement.

### Day 10: Error Analysis
- Analyzed model errors and categorized common failure patterns.
- Identified issues involving empty values, product fields, filing types, statuses, identifiers, dates, and other entities.
- Error categories included:
  - Empty-value errors: 145
  - Product/product_type review: 133
  - Filing-type errors: 69
  - Status normalization: 57
  - Filing ID/tracking review: 15
  - Date extraction: 15
  - TOI/sub-TOI: 13
  - Carrier: 9
  - Jurisdiction: 1

### Day 11: Model Comparison
- Completed the model comparison phase.

### Day 12: Inference
- Prepared and tested local inference using the fine-tuned model.

### Day 13: Gradio Application
- Developed and tested the local Gradio application.
- Local application testing used 127.0.0.1 with sharing disabled.
- Application source is not currently included in the public GitHub commit.

### Day 14: AWS Deployment
- Prepared AWS deployment resources in ap-southeast-2.
- Uploaded the model artifact to S3.
- Registered the SageMaker model.
- Initial G5 deployment was unsuccessful due to insufficient instance capacity.
- Successfully deployed using ml.g6.xlarge.
- Endpoint reached InService status.
- Successfully tested real-time inference.
- Deleted the endpoint after testing to avoid ongoing GPU hosting charges.

### Day 15: AWS Validation and Security
- Validated the deployment and endpoint teardown.
- Confirmed that no active SageMaker inference endpoint remained.
- S3 artifacts and SageMaker model registration may remain.
- Final AWS billing verification remains necessary.

### Day 16: Documentation
- Prepared project architecture and final documentation.
- Documented dataset preparation, model training, evaluation, inference, deployment, limitations, and responsible-use considerations.

### Day 17: GitHub and Handover
- Initialized the local Git repository.
- Created the initial project commit.
- Added and pushed the root README.
- Verified that the public GitHub repository and README render correctly.
- Confirmed that the local tracked branch is synchronized with origin/main.
- Kept unrelated and unreviewed local files uncommitted.

GitHub repository:
https://github.com/Rajithvarada/US_Health_Insurance_AI

Current branch: main

Latest pushed commit:
a733665 – Add root README for entity extraction project

## Dataset Summary

- Raw records: 5,000
- Standardized records: 4,925
- OLD-schema records: 2,150
- NEW-schema records: 2,775
- Excluded SPAN_LIST records: 75
- Train: 3,340
- Validation: 835
- Test: 750
- Split seed: 42
- Dataset split overlap: 0

## Extraction Schema

The model extracts these 13 fields:

1. carrier
2. jurisdiction
3. product
4. product_type
5. filing_id
6. state_tracking_number
7. filing_type
8. filing_status
9. submission_date
10. requested_effective_date
11. disposition_date
12. toi_code
13. sub_toi_code

Extraction rules require explicit evidence from the source text. Unsupported inferences must be avoided.

## Model Configuration

- Base model: Qwen/Qwen2.5-1.5B-Instruct
- Fine-tuning: QLoRA
- Quantization: 4-bit NF4 with double quantization
- LoRA rank: 8
- LoRA alpha: 16
- Training epochs: 2
- Learning rate: 0.0001
- Maximum sequence length: 1,024 tokens

## Evaluation Results

Evaluation on 750 held-out test records:

| Metric | Result |
|---|---:|
| Precision | 95.58% |
| Recall | 97.90% |
| Entity-level F1 | 96.72% |
| Exact-match accuracy | 54.13% |
| Entity-level accuracy | 95.31% |
| Invalid JSON rate | 0.00% |

Precision, recall, and F1 use strict entity-level exact string matching. Exact match requires all 13 fields to match. Valid JSON does not guarantee semantically correct extraction.

## AWS Status

- Region: ap-southeast-2
- Successful test instance: ml.g6.xlarge
- Real-time inference: Successfully tested
- SageMaker endpoint: Deleted after testing
- Active inference endpoint: None
- S3 model artifact and SageMaker model registration: May remain
- Final billing and storage-cost verification: Pending

## Public Repository Scope

The public repository currently contains the initial reviewed source files and root README.

The following are not included in the public repository:
- Original and processed datasets
- Base model weights
- Fine-tuned adapter weights and checkpoints
- Generated evaluation outputs
- Private deployment artifacts
- Unreviewed local scripts and files

The Gradio application was tested locally, but its source file is not part of the current public commit.

## Remaining Handover Tasks

1. Review the current GitHub repository file list.
2. Review untracked files individually before considering them for publication.
3. Perform final secret and sensitive-data checks before any additional commit.
4. Review setup instructions and dependency documentation.
5. Prepare a final handover checklist and project summary.
6. Verify AWS Billing dashboard for any remaining storage or resource charges.
7. Obtain approval before staging or pushing any additional files.

## Known Limitations

- Model predictions can still contain extraction errors.
- Exact-match accuracy is lower than entity-level F1.
- Production-scale reliability, throughput, and cost have not been established.
- Human review is recommended before consequential insurance or regulatory decisions.
- This project is for educational and demonstration purposes, not a substitute for professional review.

## Overall Status

Core dataset preparation, QLoRA fine-tuning, evaluation, error analysis, local inference, Gradio testing, AWS deployment validation, and initial GitHub publication have been completed.

Day 17 handover work is still in progress. The remaining tasks must be reviewed and verified before declaring the project fully handed over.
