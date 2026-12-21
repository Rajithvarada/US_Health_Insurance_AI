

\# Model Selection Justification – Entity Extraction



\## 1. Primary Candidate



\- Model: Qwen/Qwen2.5-1.5B-Instruct

\- Model type: Instruction-tuned causal language model

\- Intended task: Structured entity extraction using supervised fine-tuning.

\- Fine-tuning approach: 4-bit QLoRA.



\## 2. Selection Rationale



Qwen2.5-1.5B-Instruct is selected as the primary candidate for the initial Entity Extraction training configuration for the following reasons:



1\. It is a relatively compact instruction-tuned model suitable for experimentation in a resource-constrained environment.

2\. Its tokenizer and chat template are available through the Transformers ecosystem.

3\. It supports parameter-efficient fine-tuning using PEFT and LoRA.

4\. 4-bit quantization can reduce base-model memory requirements during fine-tuning.

5\. The project already has a Qwen-specific SFT dataset prepared and validated.

6\. The existing environment has been checked for compatibility with the required training libraries.



\## 3. Hardware Constraints



\- GPU: NVIDIA GeForce RTX 2050

\- VRAM: 4 GB

\- CUDA-enabled PyTorch environment.

\- FP16 support: Available.

\- Proposed quantization: 4-bit NF4.

\- Proposed maximum GPU memory allocation: 3 GiB.

\- Gradient checkpointing: Enabled.



The proposed configuration is designed around limited GPU memory. Actual model-loading and training feasibility must still be verified through controlled execution.



\## 4. Fine-Tuning Strategy



QLoRA is proposed to reduce GPU memory usage by keeping the base model quantized and training lightweight LoRA adapter parameters.



Proposed settings:



\- LoRA rank: 8

\- LoRA alpha: 16

\- LoRA dropout: 0.05

\- Quantization: 4-bit NF4

\- Double quantization: Enabled

\- Compute dtype: FP16

\- Target modules: Attention and MLP projection layers.



\## 5. Alternative Models Considered



The following alternatives were mentioned during project discussions:



\- Mistral

\- Amazon Nova 2 Lite



These alternatives are recorded as model-scope considerations. They have not been benchmarked against the current Qwen configuration using the same dataset, hardware and evaluation methodology.



Their implementation and comparison are not assumed to be part of the current training configuration.



\## 6. Model Selection Status



Qwen2.5-1.5B-Instruct is the primary candidate used to prepare the current reproducible training configuration.



This is a provisional engineering choice, not a claim that Qwen has outperformed the alternatives.



Final comparative model selection would require a clearly defined model scope and comparable evaluation results.



\## 7. Training Data



\- Training dataset: entity\_dataset\_qwen\_sft\_train.jsonl

\- Training records: 3,340

\- Validation dataset: entity\_dataset\_qwen\_sft\_validation.jsonl

\- Validation records: 835

\- Test dataset: Kept separate and excluded from training and validation.



\## 8. Evaluation Plan



After training, evaluate the model using the separate test dataset.



Evaluation should include:



\- Exact entity extraction correctness.

\- Per-entity precision, recall and F1.

\- Overall extraction performance.

\- Invalid or missing field analysis.

\- Hallucination and unsupported extraction checks.

\- Inference latency and GPU memory usage.



No performance result is claimed before actual training and evaluation.



\## 9. Conclusion



Qwen2.5-1.5B-Instruct with 4-bit NF4 QLoRA is the current primary candidate for the Entity Extraction training preparation.



The configuration is designed for the available 4 GB GPU environment. Training feasibility and model quality remain to be established through actual experiments.



