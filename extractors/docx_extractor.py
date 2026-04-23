import argparse
from docx import Document
import os

DOCX_FIELD_MAP = {
    "party a": "counterparty",
    "initial valuation date": "initial_valuation_date",
    "notional amount (n)": "notional",
    "notional amount": "notional",
    "notional": "notional",
    "valuation date": "valuation_date",
    "termination date": "maturity",
    "underlying": "underlying",
    "coupon (c)": "coupon",
    "coupon": "coupon",
    "barrier (b)": "barrier",
    "barrier": "barrier",
    "business day": "calendar",
}

def normalize_label(text: str) -> str:
    return " ".join(text.strip().lower().split())

def run_docx_extractor(args):
    path = args.input
    if not os.path.exists(path):
        raise argparse.ArgumentTypeError(f"File not found: {path}")
    if not path.lower().endswith('.docx'):
        raise argparse.ArgumentTypeError("Input must be a .docx file")

    extracted_data = {
        "document_type": "docx",
        "entities": {
            "counterparty": None,
            "initial_valuation_date": None,
            "notional": None,
            "valuation_date": None,
            "maturity": None,
            "underlying": None,
            "coupon": None,
            "barrier": None,
            "calendar": None,
        },
    }

    doc = Document(path)
    for table in doc.tables:
        for row in table.rows:
            if len(row.cells) < 2:
                continue
            raw_key = row.cells[0].text.strip()
            raw_value = row.cells[1].text.strip()

            if not raw_key or not raw_value:
                continue
            normalized_key = normalize_label(raw_key)
            if normalized_key in DOCX_FIELD_MAP:
                key = DOCX_FIELD_MAP[normalized_key]
                extracted_data["entities"][key] = raw_value

    return extracted_data
