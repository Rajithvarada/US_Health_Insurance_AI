# Day 19 — Final Technical Validation Report

Date: 2026-12-20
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

## 4. Application and Deployment Evidence

- Local Gradio application was previously tested successfully.
- Recorded successful UI extraction times include 32.375s, 37.082s, 19.410s and 35.926s.
- SageMaker V3 endpoint was previously tested successfully.
- The endpoint was subsequently deleted to avoid ongoing AWS charges.
- No active SageMaker endpoint is claimed.

## 5. GitHub Handover

Repository: https://github.com/Rajithvarada/US_Health_Insurance_AI

Latest verified pushed commit:
`302bb85` — Exclude legacy QA artifacts from repository.

At the last Git status check, local and remote branches were synchronized. Additional untracked local files remained and were not pushed.

## 6. Remaining Limitations

- Independent senior/domain annotation approval is not established.
- The root-level legacy SageMaker handler differs from the V3 packaged handler.
- Production performance and cost have not been established through ongoing deployment.
- Untracked local files have not been reviewed for publication.

## 7. Day 19 Conclusion

The SageMaker V3 archive's required structure and three critical package files were verified. Previously recorded model evaluation, Gradio testing, SageMaker testing and GitHub handover evidence are documented.

This report does not claim new model training, a live endpoint, independent annotation approval or a completely clean Git working tree.

Day 19 technical validation: completed for the checks listed above.
