
import csv
import json
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]

PREDICTIONS_FILE = (
    ROOT / "entity_extraction" / "outputs"
    / "day9_evaluation" / "sample_predictions.jsonl"
)

TEST_FILE = (
    ROOT / "entity_extraction" / "data"
    / "splits" / "test.jsonl"
)

OUTPUT_DIR = (
    ROOT / "entity_extraction" / "outputs"
    / "day10_error_analysis"
)

FIELDS = [
    "carrier",
    "disposition_date",
    "filing_id",
    "filing_status",
    "filing_type",
    "jurisdiction",
    "product",
    "product_type",
    "requested_effective_date",
    "state_tracking_number",
    "sub_toi_code",
    "submission_date",
    "toi_code",
]

CATEGORY_MAP = {
    "carrier": "wrong_carrier",
    "jurisdiction": "wrong_jurisdiction",
    "product": "product_product_type_review",
    "product_type": "product_product_type_review",
    "filing_id": "filing_id_tracking_number_review",
    "state_tracking_number": "filing_id_tracking_number_review",
    "filing_type": "incorrect_filing_type",
    "filing_status": "status_normalization",
    "disposition_date": "date_extraction",
    "requested_effective_date": "date_extraction",
    "submission_date": "date_extraction",
    "toi_code": "toi_sub_toi_mistake",
    "sub_toi_code": "toi_sub_toi_mistake",
}


def load_jsonl(path):
    records = []

    with path.open("r", encoding="utf-8-sig") as file:
        for line_number, line in enumerate(file, start=1):
            if not line.strip():
                continue

            try:
                records.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise ValueError(
                    f"Invalid JSON: {path}, line {line_number}: {exc}"
                )

    return records


def classify_error(field, expected, predicted, json_valid):
    if not json_valid:
        return "json_output_format"

    if expected and not predicted:
        return "empty_value"

    return CATEGORY_MAP[field]


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    predictions = load_jsonl(PREDICTIONS_FILE)
    test_records = load_jsonl(TEST_FILE)

    if len(predictions) != 750 or len(test_records) != 750:
        raise ValueError(
            "Expected exactly 750 prediction and test records."
        )

    test_by_id = {}

    for item in test_records:
        record_id = item.get("id")

        if not record_id or record_id in test_by_id:
            raise ValueError(
                f"Missing or duplicate test ID: {record_id}"
            )

        test_by_id[record_id] = item

    prediction_ids = set()
    errors = []
    category_counts = Counter()
    field_counts = Counter()
    invalid_json_count = 0

    for result in predictions:
        record_id = result.get("id")

        if not record_id or record_id in prediction_ids:
            raise ValueError(
                f"Missing or duplicate prediction ID: {record_id}"
            )

        prediction_ids.add(record_id)

        if record_id not in test_by_id:
            raise ValueError(f"Unknown prediction ID: {record_id}")

        source = test_by_id[record_id]
        source_text = source.get("text", "")

        if not isinstance(source_text, str):
            raise ValueError(f"Invalid source text: {record_id}")

        ground_truth = result.get("ground_truth")
        prediction = result.get("prediction")
        json_valid = result.get("json_valid", False)

        if ground_truth != source.get("entities"):
            raise ValueError(
                f"Ground truth mismatch for {record_id}"
            )

        if not isinstance(prediction, dict):
            raise ValueError(
                f"Invalid prediction object: {record_id}"
            )

        if not json_valid:
            invalid_json_count += 1

        for field in FIELDS:
            expected = ground_truth.get(field, "")
            predicted = prediction.get(field, "")

            if not isinstance(expected, str):
                raise ValueError(
                    f"Invalid ground truth field: {record_id}/{field}"
                )

            if not isinstance(predicted, str):
                raise ValueError(
                    f"Invalid prediction field: {record_id}/{field}"
                )

            if expected == predicted:
                continue

            category = classify_error(
                field, expected, predicted, json_valid
            )

            errors.append({
                "id": record_id,
                "field": field,
                "category": category,
                "ground_truth": expected,
                "prediction": predicted,
                "source_text": source_text,
                "raw_output": result.get("raw_output", ""),
                "json_valid": json_valid,
                "parse_error": result.get("parse_error", ""),
            })

            category_counts[category] += 1
            field_counts[field] += 1

    if prediction_ids != set(test_by_id):
        raise ValueError("Prediction and test ID sets do not match.")

    error_file = OUTPUT_DIR / "error_examples.jsonl"

    with error_file.open("w", encoding="utf-8") as file:
        for error in errors:
            file.write(
                json.dumps(error, ensure_ascii=False) + "\n"
            )

    category_file = OUTPUT_DIR / "error_category_summary.csv"

    with category_file.open(
        "w", newline="", encoding="utf-8-sig"
    ) as file:
        writer = csv.writer(file)
        writer.writerow(["category", "error_count"])

        for category, count in category_counts.most_common():
            writer.writerow([category, count])

    field_file = OUTPUT_DIR / "error_field_summary.csv"

    with field_file.open(
        "w", newline="", encoding="utf-8-sig"
    ) as file:
        writer = csv.writer(file)
        writer.writerow(["field", "error_count"])

        for field in FIELDS:
            writer.writerow([field, field_counts[field]])

    report_file = OUTPUT_DIR / "day10_error_summary.md"

    with report_file.open("w", encoding="utf-8") as file:
        file.write("# Day 10 – Source-grounded Error Analysis\n\n")
        file.write(f"- Test records: {len(test_records)}\n")
        file.write(f"- Total field errors: {len(errors)}\n")
        file.write(f"- Invalid JSON records: {invalid_json_count}\n\n")

        file.write("## Category summary\n\n")
        file.write("| Category | Count |\n|---|---:|\n")

        for category, count in category_counts.most_common():
            file.write(f"| {category} | {count} |\n")

        file.write("\n## Field summary\n\n")
        file.write("| Field | Count |\n|---|---:|\n")

        for field in FIELDS:
            file.write(f"| {field} | {field_counts[field]} |\n")

        file.write(
            "\n## Review notes\n\n"
            "- Source text is joined by record ID from test.jsonl.\n"
            "- Ground truth is cross-validated against the test split.\n"
            "- Product and ID category labels are review groups, "
            "not confirmed confusion diagnoses.\n"
            "- Root causes require manual evidence review.\n"
            "- No training or test data has been modified.\n"
        )

    print("=" * 60)
    print("DAY 10 SOURCE-GROUNDED ERROR ANALYSIS")
    print("=" * 60)
    print(f"Prediction records: {len(predictions)}")
    print(f"Test records: {len(test_records)}")
    print(f"Total field errors: {len(errors)}")
    print(f"Invalid JSON records: {invalid_json_count}")
    print("\nError categories:")

    for category, count in category_counts.most_common():
        print(f"{category}: {count}")

    print("\nGenerated files:")
    print(error_file)
    print(category_file)
    print(field_file)
    print(report_file)


if __name__ == "__main__":
    main()
