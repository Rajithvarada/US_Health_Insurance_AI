# Day 19 — Final Technical Validation Report

Date: 2026-12-21
Project: US Health Insurance Entity Extraction

## 1. SageMaker V3 Package Validation

Status: PASS

- V3 archive: `model_day14_v3.tar.gz`
- Archive listing completed successfully: 39 entries.
- Required components verified:
  - `base_model/`
  - `adapter/`
  - `base_model/model.safetensors`
  - `code/inference.py`
  - `code/requirements.txt`
  - `config/system_prompt.txt`

## 2. Package File Consistency

Status: PASS

SHA-256 comparisons confirmed that the following local model-folder files match the corresponding files extracted from the V3 archive:

- `code/inference.py`
- `code/requirements.txt`
- `config/system_prompt.txt`

The separate root-level `sagemaker/code/inference.py` has a different hash. It is not the handler included in the verified V3 archive.

## 3. Previous Model Evaluation

Held-out test set: 750 records.

- Precision: 95.58%
- Recall: 97.90%
- Entity-level F1: 96.72%
- Exact 13-field match: 54.13%
- Invalid JSON rate: 0.00%
- Missing field rate: 2.03%
- Hallucination rate: 4.42%

These are previously recorded evaluation results, not a new Day 19 evaluation.

## 4. Base Model vs Fine-Tuned Model Comparison

Status: COMPLETED - corrected post-processing evaluation.

Both models were evaluated on the same 750-record held-out test set using
the same 13-field exact string-match metric definitions.

The base model's original evaluator did not remove Markdown code fences.
A corrected post-processing evaluation removed optional fences before
JSON parsing. No model inference was rerun for this correction.

| Metric | Base Qwen2.5-1.5B | Fine-tuned Qwen2.5-1.5B |
|---|---:|---:|
| Precision | 60.91% | 95.58% |
| Recall | 94.21% | 97.90% |
| Entity-level F1 | 73.98% | 96.72% |
| Exact 13-field match | 0.40% | 54.13% |
| Entity-level accuracy | 65.62% | 95.31% |
| Invalid JSON rate | 0.27% | 0.00% |
| Missing field rate | 4.09% | 2.03% |
| Hallucination rate | 39.09% | 4.42% |

### Output parsing and schema audit

- Base model: 750/750 outputs were Markdown-fenced; 748 were parseable
  after fence removal; 743 passed exact 13-field schema validation.
- Fine-tuned model: 750/750 outputs were parseable; all 750 passed
  exact 13-field schema validation.
- Schema validity and JSON parse validity are reported separately.
- Hallucination rate here measures non-empty predictions that do not
  exactly match the corresponding ground-truth value.

### Evaluation artifacts

Corrected comparison artifacts are saved locally under:

`entity_extraction/outputs/day9_comparison_corrected/`

The outputs directory is excluded from Git by `.gitignore`. The original
evaluation outputs and reports were preserved.

This comparison supports a substantial improvement after fine-tuning
on this held-out test set. It does not establish independent external
validation or production performance.

## 5. Application and Deployment Evidence

- Local Gradio application was previously tested successfully.
- Recorded successful UI extraction times include 32.375s, 37.082s, 19.410s and 35.926s.
- SageMaker V3 endpoint was previously tested successfully.
- The endpoint was subsequently deleted to avoid ongoing AWS charges.
- No active SageMaker endpoint is claimed.

## 6. GitHub Handover

Repository: https://github.com/Rajithvarada/US_Health_Insurance_AI

Latest verified pushed commit:
`302bb85` — Exclude legacy QA artifacts from repository.

At the last Git status check, local and remote branches were synchronized. Additional untracked local files remained and were not pushed.

## 7. Remaining Limitations

- Independent senior/domain annotation approval is not established.
- The root-level legacy SageMaker handler differs from the V3 packaged handler.
- Production performance and cost have not been established through ongoing deployment.
- Untracked local files have not been reviewed for publication.

## 8. Day 19 Conclusion

The SageMaker V3 archive's required structure and three critical package files were verified. Previously recorded model evaluation, Gradio testing, SageMaker testing and GitHub handover evidence are documented.

This report does not claim new model training, a live endpoint, independent annotation approval or a completely clean Git working tree.

Day 19 technical validation: completed for the checks listed above.
