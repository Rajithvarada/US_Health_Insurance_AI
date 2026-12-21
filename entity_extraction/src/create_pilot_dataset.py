import json
from pathlib import Path

OUTPUT = Path("entity_extraction/data/raw/entity_extraction_pilot.jsonl")

KEYS = [
    "jurisdiction", "product", "product_type", "company_name",
    "filing_id", "filing_type", "filing_status", "toi", "sub_toi",
    "submission_date", "requested_effective_date", "disposition_date",
    "state_tracking_number"
]

examples = [
    ("ABC Insurance submitted a personal auto insurance rate filing in California.",
     {"jurisdiction":"California","product":"Auto Insurance","product_type":"Personal","company_name":"ABC Insurance","filing_type":"Rate"}),

    ("Summit Mutual filed a commercial property insurance form in Utah. Type of Insurance: Property. Sub-Type of Insurance: Commercial Property.",
     {"jurisdiction":"Utah","product":"Property Insurance","product_type":"Commercial","company_name":"Summit Mutual","filing_type":"Form","toi":"Property","sub_toi":"Commercial Property"}),

    ("Northstar Life Insurance submitted a life insurance rate filing in New York on 2026-02-10.",
     {"jurisdiction":"New York","product":"Life Insurance","company_name":"Northstar Life Insurance","filing_type":"Rate","submission_date":"2026-02-10"}),

    ("A homeowners insurance filing with SERFF Tracking Number ABC-2026-001 is pending in Texas.",
     {"jurisdiction":"Texas","product":"Homeowners Insurance","filing_id":"ABC-2026-001","filing_status":"Pending"}),

    ("Pioneer Insurance requested an effective date of 2026-07-01 for its commercial auto insurance filing in Ohio.",
     {"jurisdiction":"Ohio","product":"Auto Insurance","product_type":"Commercial","company_name":"Pioneer Insurance","requested_effective_date":"2026-07-01"}),

    ("The health insurance form filing submitted by Green Valley Health was approved in Arizona.",
     {"jurisdiction":"Arizona","product":"Health Insurance","company_name":"Green Valley Health","filing_type":"Form","filing_status":"Approved"}),

    ("Evergreen Insurance submitted a personal homeowners insurance filing in Oregon. State Tracking Number: OR-77821.",
     {"jurisdiction":"Oregon","product":"Homeowners Insurance","product_type":"Personal","company_name":"Evergreen Insurance","state_tracking_number":"OR-77821"}),

    ("The workers compensation rate filing in Nevada was rejected on 2026-03-15.",
     {"jurisdiction":"Nevada","product":"Workers Compensation Insurance","filing_type":"Rate","filing_status":"Rejected","disposition_date":"2026-03-15"}),

    ("Metro Insurance filed a commercial general liability insurance rate filing in Florida. Type of Insurance: Casualty. Sub-Type of Insurance: Other Liability.",
     {"jurisdiction":"Florida","product":"General Liability Insurance","product_type":"Commercial","company_name":"Metro Insurance","filing_type":"Rate","toi":"Casualty","sub_toi":"Other Liability"}),

    ("SERFF Tracking Number XYZ-2026-045 was submitted in Washington on 2026-01-20 and approved on 2026-02-18.",
     {"jurisdiction":"Washington","filing_id":"XYZ-2026-045","submission_date":"2026-01-20","filing_status":"Approved","disposition_date":"2026-02-18"}),

    ("Oceanic Insurance submitted a marine insurance form filing in Maine.",
     {"jurisdiction":"Maine","product":"Marine Insurance","company_name":"Oceanic Insurance","filing_type":"Form"}),

    ("A personal umbrella insurance rate filing is pending in Colorado with State Tracking Number CO-90210.",
     {"jurisdiction":"Colorado","product":"Umbrella Insurance","product_type":"Personal","filing_type":"Rate","filing_status":"Pending","state_tracking_number":"CO-90210"}),

    ("Redwood Assurance submitted a commercial property insurance filing in Georgia with requested effective date 2026-09-01.",
     {"jurisdiction":"Georgia","product":"Property Insurance","product_type":"Commercial","company_name":"Redwood Assurance","requested_effective_date":"2026-09-01"}),

    ("The dental insurance filing was withdrawn in Illinois.",
     {"jurisdiction":"Illinois","product":"Dental Insurance","filing_status":"Withdrawn"}),

    ("Blue Sky Insurance submitted a personal auto insurance form filing in Indiana on 2026-04-05. Filing ID: BS-IND-2026-12.",
     {"jurisdiction":"Indiana","product":"Auto Insurance","product_type":"Personal","company_name":"Blue Sky Insurance","filing_id":"BS-IND-2026-12","filing_type":"Form","submission_date":"2026-04-05"}),

    ("A commercial flood insurance filing in Louisiana has a requested effective date of 2026-10-01.",
     {"jurisdiction":"Louisiana","product":"Flood Insurance","product_type":"Commercial","requested_effective_date":"2026-10-01"}),

    ("Cedar Insurance received approval for its renters insurance rate filing in Michigan on 2026-05-12.",
     {"jurisdiction":"Michigan","product":"Renters Insurance","company_name":"Cedar Insurance","filing_type":"Rate","filing_status":"Approved","disposition_date":"2026-05-12"}),

    ("The filing in Pennsylvania has SERFF Tracking Number PA-2026-300 and State Tracking Number ST-55001.",
     {"jurisdiction":"Pennsylvania","filing_id":"PA-2026-300","state_tracking_number":"ST-55001"}),

    ("Silverline Insurance submitted a commercial inland marine insurance filing in Virginia. Type of Insurance: Property. Sub-Type of Insurance: Inland Marine.",
     {"jurisdiction":"Virginia","product":"Inland Marine Insurance","product_type":"Commercial","company_name":"Silverline Insurance","toi":"Property","sub_toi":"Inland Marine"}),

    ("A life insurance filing was submitted in New Jersey on 2026-06-01. Its requested effective date is 2026-08-01.",
     {"jurisdiction":"New Jersey","product":"Life Insurance","submission_date":"2026-06-01","requested_effective_date":"2026-08-01"})
]

OUTPUT.parent.mkdir(parents=True, exist_ok=True)

with OUTPUT.open("w", encoding="utf-8") as file:
    for index, (text, values) in enumerate(examples, start=1):
        entities = {key: "" for key in KEYS}
        entities.update(values)

        record = {
            "id": f"ENT{index:04d}",
            "text": text,
            "entities": entities
        }
        file.write(json.dumps(record, ensure_ascii=False) + "\n")

print(f"Created {len(examples)} records: {OUTPUT}")
