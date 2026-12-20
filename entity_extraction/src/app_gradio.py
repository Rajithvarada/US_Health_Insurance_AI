import json
import logging
import sys
import time
from datetime import datetime
from pathlib import Path

import gradio as gr

# ------------------------------------------------------------
# PATHS AND BACKEND
# ------------------------------------------------------------

ROOT = Path(__file__).resolve().parents[2]
ENTITY_ROOT = ROOT / "entity_extraction"
OUTPUT_DIR = ENTITY_ROOT / "outputs" / "day13_application"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(Path(__file__).resolve().parent))
import inference_qwen_qlora as backend

FIELDS = backend.FIELDS

LOG_FILE = OUTPUT_DIR / "application.log"

logger = logging.getLogger("gradio_application")
logger.setLevel(logging.INFO)
logger.propagate = False

if not logger.handlers:
    file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(
        logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
    )
    logger.addHandler(file_handler)

# ------------------------------------------------------------
# SAMPLE INPUTS
# ------------------------------------------------------------

SAMPLES = {
    "Sample 1 - Acme Health": (
        "Acme Health Insurance Company submitted a Form filing "
        "in Texas on January 15, 2026. Filing ID is ACME-2026-001. "
        "State tracking number is TX-2026-1001. The filing is "
        "Approved and has an effective date of July 1, 2026. "
        "The product is Secure Health Plan. TOI code is H16."
    ),
    "Sample 2 - Blue Ridge Health": (
        "Blue Ridge Health Insurance Company filed a Rate and Form "
        "submission for its commercial product MountainCare PPO "
        "in Virginia. Filing ID BRH-2026-45821. State tracking "
        "number VA-INS-2026-7731. Submitted on March 12, 2026. "
        "Requested effective date is August 1, 2026. The filing "
        "is currently Pending. TOI H16.02 and Sub-TOI H16.02.001."
    ),
    "Sample 3 - Evergreen Health": (
        "Evergreen Health Insurance filed a Form filing in Ohio. "
        "Filing ID EHI-2026-9001. The filing is Approved."
    ),
}

# ------------------------------------------------------------
# EXTRACTION CALLBACK
# ------------------------------------------------------------

def extract_from_ui(source_text, model, tokenizer, system_prompt):
    start_time = time.perf_counter()

    try:
        result = backend.extract_entities(
            model,
            tokenizer,
            system_prompt,
            source_text,
        )

        elapsed = time.perf_counter() - start_time

        if result["success"]:
            status = "SUCCESS: Entity extraction completed."
            entities = result["entities"]
        else:
            status = (
                f"ERROR ({result.get('error_type', 'unknown')}): "
                f"{result.get('error', 'Extraction failed.')}"
            )
            entities = {field: "" for field in FIELDS}

        result["response_time_seconds"] = round(elapsed, 3)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        output_file = OUTPUT_DIR / f"extraction_{timestamp}.json"

        with output_file.open("w", encoding="utf-8") as file:
            json.dump(
                result,
                file,
                indent=2,
                ensure_ascii=False,
            )

        logger.info(
            "UI extraction completed | success=%s | time=%.3fs",
            result["success"],
            elapsed,
        )

        field_values = [
            entities.get(field, "")
            for field in FIELDS
        ]

        return (
            status,
            *field_values,
            result,
            str(output_file),
            f"{elapsed:.3f} seconds",
        )

    except Exception as exc:
        elapsed = time.perf_counter() - start_time
        logger.exception("Unexpected Gradio callback failure.")

        error_result = {
            "success": False,
            "error_type": "application_error",
            "error": str(exc),
            "entities": None,
            "response_time_seconds": round(elapsed, 3),
        }

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        output_file = OUTPUT_DIR / f"extraction_error_{timestamp}.json"

        with output_file.open("w", encoding="utf-8") as file:
            json.dump(error_result, file, indent=2)

        return (
            f"APPLICATION ERROR: {exc}",
            *([""] * len(FIELDS)),
            error_result,
            str(output_file),
            f"{elapsed:.3f} seconds",
        )


# ------------------------------------------------------------
# GRADIO APPLICATION
# ------------------------------------------------------------

def build_app(model, tokenizer, system_prompt):

    with gr.Blocks(
        title="US Health Insurance Entity Extraction",
    ) as demo:

        gr.Markdown(
            """
            # US Health Insurance Entity Extraction

            **Fine-tuned Qwen 2.5 - QLoRA Model**

            Extract structured information from US health insurance
            filing text using the trained entity extraction model.
            """
        )

        with gr.Row():
            sample_dropdown = gr.Dropdown(
                choices=list(SAMPLES.keys()),
                label="Choose a sample filing",
                value=list(SAMPLES.keys())[0],
            )
            load_sample_button = gr.Button("Load Sample")

        input_text = gr.Textbox(
            label="Filing Text Input",
            placeholder="Paste the insurance filing text here...",
            lines=10,
        )

        load_sample_button.click(
            fn=lambda name: SAMPLES[name],
            inputs=sample_dropdown,
            outputs=input_text,
        )

        extract_button = gr.Button(
            "Extract Entities",
            variant="primary",
        )

        status_output = gr.Textbox(
            label="Extraction Status",
            interactive=False,
        )

        gr.Markdown("## Extracted Entity Fields")

        entity_outputs = []

        with gr.Column():
            for field in FIELDS:
                entity_outputs.append(
                    gr.Textbox(
                        label=field,
                        interactive=False,
                    )
                )

        with gr.Row():
            response_time = gr.Textbox(
                label="Model Response Time",
                interactive=False,
            )

        gr.Markdown("## JSON Output")

        json_output = gr.JSON(
            label="Structured Extraction Result",
        )

        download_output = gr.File(
            label="Download JSON Result",
        )

        extract_button.click(
            fn=lambda text: extract_from_ui(
                text,
                model,
                tokenizer,
                system_prompt,
            ),
            inputs=input_text,
            outputs=[
                status_output,
                *entity_outputs,
                json_output,
                download_output,
                response_time,
            ],
        )

        gr.Markdown(
            """
            ---
            **Model:** Qwen2.5-1.5B-Instruct + trained QLoRA adapter

            **Output schema:** 13 entity fields

            **Note:** Model output is subject to input quality and
            model extraction accuracy.
            """
        )

    demo.queue(default_concurrency_limit=1)

    return demo


# ------------------------------------------------------------
# APPLICATION STARTUP
# ------------------------------------------------------------

def main():

    logger.info("Starting Gradio application.")

    print("Loading system prompt...")
    system_prompt = backend.load_system_prompt()

    print("Loading fine-tuned Qwen model and adapter...")
    model, tokenizer = backend.load_model()

    print("Building Gradio interface...")
    demo = build_app(
        model,
        tokenizer,
        system_prompt,
    )

    logger.info("Launching Gradio application.")

    demo.launch(
        server_name="127.0.0.1",
        server_port=7860,
        share=False,
    )


if __name__ == "__main__":
    main()
