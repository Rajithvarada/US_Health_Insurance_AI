# US Health Insurance Entity Extraction - Architecture



## 1. Architecture Overview



This project uses a fine-tuned Qwen2.5-1.5B-Instruct language model to extract structured entities from US health insurance filing text.



The system includes dataset preparation, model fine-tuning, evaluation, error analysis, local inference, a Gradio application, and AWS SageMaker deployment testing.



## 2. High-Level Workflow



```text

Raw Filing Dataset

&#x20;      |

&#x20;      v

Dataset Audit and Schema Review

&#x20;      |

&#x20;      v

Ground-Truth Review

&#x20;      |

&#x20;      v

Train / Validation / Test Split

&#x20;      |

&#x20;      v

Qwen SFT Data Preparation

&#x20;      |

&#x20;      v

Qwen2.5-1.5B-Instruct + QLoRA

&#x20;      |

&#x20;      v

Model Evaluation

&#x20;      |

&#x20;      v

Error Analysis

&#x20;      |

&#x20;      v

Inference Pipeline

&#x20;      |

&#x20;      +----------------------+

&#x20;      |                      |

&#x20;      v                      v

Local CLI              Gradio Application

&#x20;      |

&#x20;      v

AWS SageMaker Deployment

(Tested; endpoint deleted)

```



## 3. Dataset Layer



\- Raw dataset: 5,000 records.

\- Standardized dataset: 4,925 records.

\- Training records: 3,340.

\- Validation records: 835.

\- Test records: 750.

\- Split seed: 42.

\- SPAN\_LIST batch was quarantined and excluded.



The model extracts these 13 fields:



1\. carrier

2\. disposition\_date

3\. filing\_id

4\. filing\_status

5\. filing\_type

6\. jurisdiction

7\. product

8\. product\_type

9\. requested\_effective\_date

10\. state\_tracking\_number

11\. sub\_toi\_code

12\. submission\_date

13\. toi\_code



All output values are strings. Missing values are represented by empty strings. The model should not infer unsupported information.



## 4. Model and Training Layer



\- Base model: Qwen/Qwen2.5-1.5B-Instruct.

\- Fine-tuning: QLoRA.

\- Quantization: 4-bit NF4 with double quantization.

\- LoRA rank: 8.

\- LoRA alpha: 16.

\- Epochs: 2.

\- Maximum sequence length: 1,024.

\- Learning rate: 0.0001.

\- Final adapter: `outputs/qwen\_qlora\_day7\_final`.



## 5. Evaluation Layer



Evaluation was performed on the held-out test dataset of 750 records.



| Metric | Result |

|---|---:|

| Precision | 95.58% |

| Recall | 97.90% |

| F1 Score | 96.72% |

| Exact Match Accuracy | 54.13% |

| Entity-level Accuracy | 95.31% |

| Invalid JSON Rate | 0.00% |



F1 is an entity-level metric. It does not mean 96.72% of complete records have every field correct. Complete-record exact match accuracy was 54.13%.



## 6. Inference Layer



Main inference module: `src/inference\_qwen\_qlora.py`



The inference pipeline:



1\. Accepts filing text through CLI text or file input.

2\. Loads the base model, adapter, and system prompt.

3\. Prepares tokenized inputs.

4\. Generates entity predictions.

5\. Parses the generated JSON.

6\. Validates the expected 13-field schema.

7\. Returns structured entities or an error response.

8\. Records inference and error information in logs.



## 7. Application Layer



Main application: `src/app\_gradio.py`



The Gradio application provides:



\- Filing text input.

\- Sample input loading.

\- Entity extraction.

\- Extraction status.

\- Individual entity outputs.

\- Structured JSON output.

\- Response time.

\- Downloadable extraction output.



Application configuration:



\- Host: `127.0.0.1`

\- Port: `7860`

\- Public sharing: Disabled (`share=False`).



## 8. AWS SageMaker Deployment Layer



\- AWS Region: `ap-southeast-2`.

\- Instance type: `ml.g6.xlarge`.

\- SageMaker model: `us-health-insurance-qwen-qlora-day14-v3`.

\- Endpoint configuration: `us-health-insurance-qwen-day14-v3-config`.

\- Endpoint: `us-health-insurance-qwen-day14-v3-endpoint`.



The V3 model was deployed and a real-time inference test returned a successful 13-field response.



The endpoint was deleted after testing to avoid ongoing GPU hosting charges. The SageMaker model, endpoint configuration, and S3 artifact were retained.



\*\*Current status:\*\* No active SageMaker inference endpoint.



## 9. Security and Monitoring



\- S3 public access block settings were verified.

\- S3 default encryption was verified as AES256.

\- SageMaker execution-role trust policy was verified.

\- IAM inline permissions were inspected.

\- CloudWatch metrics and endpoint logs were reviewed.

\- One CloudWatch error period remains without a confirmed root cause.



## 10. Limitations



\- Model predictions can contain extraction errors even when JSON is valid.

\- Product, filing type, filing status, and product type require further improvement.

\- Predictions should be checked against the original filing text.

\- Test results do not guarantee production performance.

\- Production-scale throughput and cost have not been established.

\- Human review is recommended for consequential filing decisions.



## 11. Related Documentation



\- `../README.md`

\- `day\_01\_project\_audit\_report.md`

\- `day\_02\_dataset\_audit\_report.md`

\- `day\_03\_schema\_audit\_report.md`

\- `day\_04\_dataset\_consolidation\_audit.md`

\- `day\_05\_duplicate\_and\_leakage\_audit.md`

\- `model\_selection\_justification.md`

\- `../outputs/day9\_evaluation/evaluation\_report.md`

\- `../outputs/day10\_error\_analysis/day10\_error\_summary.md`

\- `../outputs/day11\_model\_comparison/day11\_qwen\_baseline\_comparison.md`

\- `../../reports/phase10\_aws\_deployment\_report.md`
