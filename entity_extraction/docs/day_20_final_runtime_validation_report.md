# Day 20 – Final Runtime Validation Report

Date: 2026-12-21

## 1. Application Startup

- Gradio application started successfully.
- Fine-tuned Qwen2.5-1.5B-Instruct model and QLoRA adapter loaded successfully.
- Local interface available at `http://127.0.0.1:7860`.
- No blocking startup errors observed.
- Triton warning was non-blocking.

## 2. Sample Filing Validation

Sample: Acme Health

- Extraction completed successfully.
- All 13 schema fields were returned.
- 10 fields populated with expected values.
- `disposition_date`, `product_type`, and `sub_toi_code` remained blank because they were not explicitly present in the sample.
- Result: PASS.

## 3. Custom Filing Validation

Input: Blue Cross Health Insurance Company, North Carolina filing.

- Extraction completed successfully.
- 10 fields populated correctly.
- `disposition_date` and `product_type` remained blank as expected.
- `toi_code` was explicitly provided as `HMO` but returned blank.
- The same input was tested again and `toi_code` was omitted again.
- Result: PARTIAL PASS.

### Observed issue

The model repeatedly failed to extract the explicitly supplied `toi_code` value (`HMO`) in this test. This is a reproducible field-level extraction issue and requires further model/dataset investigation.

## 4. Chat/Q&A Validation

- Chat/Q&A interface generated responses successfully.
- A question about `submission_date`, `requested_effective_date`, and `disposition_date` exposed factual inaccuracies.
- The Chat/Q&A interface remains experimental and is not validated as a reliable general-purpose filing assistant.

## 5. Overall Runtime Assessment

- Gradio application startup: PASS.
- Fine-tuned model loading: PASS.
- Sample filing extraction: PASS.
- Custom filing extraction: PARTIAL PASS.
- Chat/Q&A factual reliability: NOT VALIDATED.

## 6. Limitations

- Runtime checks do not establish production readiness.
- The observed `toi_code` omission remains unresolved.
- Independent domain-expert approval has not been established.
- The SageMaker endpoint was previously deleted; no live AWS endpoint is currently running.

## 7. Final Status

Day 20 runtime validation completed with one reproducible extraction issue documented.

The application is operational locally, but the observed extraction limitation and experimental Chat/Q&A behavior must be considered before production use.