# Day 16 - Final Documentation Report



## 1. Objective



The objective of Day 16 was to organize and prepare the project documentation for the US Health Insurance Entity Extraction system.



## 2. Documentation Created and Verified



### 2.1 Project README



File: `entity\_extraction/README.md`



\- Project overview and objectives.

\- Base model and fine-tuning configuration.

\- Extracted entity fields.

\- Dataset details.

\- Environment and dependencies.

\- Project structure.

\- Evaluation results.

\- Local inference instructions.

\- Gradio application details.

\- AWS SageMaker deployment summary.

\- Limitations and project status.



**Status:** Created and verified.



### 2.2 Architecture Document



File: `entity\_extraction/docs/architecture.md`



The architecture document describes:



\- Dataset preparation and audit workflow.

\- Train, validation, and test split.

\- Qwen2.5-1.5B-Instruct model and QLoRA fine-tuning.

\- Evaluation and error analysis.

\- Local inference pipeline.

\- Gradio application.

\- AWS SageMaker deployment and teardown.

\- Security, monitoring, and limitations.



**Status:** Created and headings verified.



## 3. Existing Project Documentation



The following earlier documentation is retained:



\- Day 1 project audit report.

\- Day 2 annotation quality and dataset audit reports.

\- Day 3 schema audit and missing ID investigation.

\- Day 4 dataset consolidation audit.

\- Day 5 duplicate and leakage audit.

\- Model selection justification.

\- Day 9 evaluation report.

\- Day 10 error analysis summary.

\- Day 11 Qwen baseline comparison.

\- Phase 10 AWS deployment report.



## 4. Model and Evaluation Summary



\- Base model: Qwen/Qwen2.5-1.5B-Instruct.

\- Fine-tuning method: QLoRA.

\- Standardized dataset: 4,925 records.

\- Training records: 3,340.

\- Validation records: 835.

\- Test records: 750.

\- Precision: 95.58%.

\- Recall: 97.90%.

\- F1 Score: 96.72%.

\- Exact Match Accuracy: 54.13%.

\- Invalid JSON Rate: 0.00%.



F1 is an entity-level metric. Exact Match Accuracy represents the percentage of complete records with all expected fields matching exactly.



## 5. Application and Deployment Summary



\- Local CLI inference was tested successfully.

\- Gradio application was implemented and tested locally.

\- AWS SageMaker V3 deployment was tested successfully.

\- A real-time inference request returned a valid 13-field response.

\- The SageMaker endpoint was deleted after testing to avoid ongoing GPU hosting charges.

\- The SageMaker model, endpoint configuration, and S3 artifact were retained.



**Current AWS endpoint status:** No active inference endpoint.



## 6. Known Limitations



\- Some entity extraction errors remain.

\- Product, filing type, filing status, and product type need further improvement.

\- One CloudWatch error period remains without a confirmed root cause.

\- Production-scale throughput and cost have not been established.

\- Human review is recommended for consequential filing decisions.



## 7. Day 16 Verification Status



| Item | Status |

|---|---|

| Project README | Created and verified |

| Architecture document | Created and headings verified |

| Existing documentation | Retained |

| Final documentation report | Saved and headings verified |



## 8. Conclusion



The project documentation has been organized to describe the dataset, model training, evaluation, inference, application, and AWS deployment workflow.



The documentation records the verified results and known limitations without claiming unverified production readiness.



**Day 16 status:** Documentation files saved and verified. Day 16 documentation preparation completed.
