import spacy
import os
import re
import argparse

nlp = spacy.load("en_core_web_sm")

def run_chat_extractor(args):
    path = args.input
    if not os.path.exists(path):
        raise argparse.ArgumentTypeError(f"File not found: {path}")
    if not path.lower().endswith('.txt'):
        raise argparse.ArgumentTypeError("Input must be a .txt file")

    with open(path, 'r', encoding='utf-8') as f:
        text = f.read()
    doc = nlp(text)

    raw_entities = [{"text": ent.text, "label": ent.label_} for ent in doc.ents]
    
    extracted_data = {
        "document_type": "chat",
        "entities": {
            "counterparty": None,
            "notional": None,
            "isin": None,
            "underlying": None,
            "maturity": None,
            "bid": None,
            "offer": None,
            "payment_frequency": None,
        },
        "ner_raw_output": raw_entities
    }
    
    for ent in doc.ents:
        if ent.label_ == "ORG" and "BANK" in ent.text.upper():
            extracted_data["entities"]["counterparty"] = ent.text

    isin_match = re.search(r'[A-Z]{2}[A-Z0-9]{10}', text)
    if isin_match:
        extracted_data["entities"]["isin"] = isin_match.group()
        underlying_match = re.search(rf'{isin_match}\s+(.*?)\s+\d{{2}}/\d{{2}}/\d{{2}}', text, re.IGNORECASE)
        if underlying_match:
            extracted_data["entities"]["underlying"] = underlying_match.group(1).strip()
    notional_match = re.search(r'(\d+(?:\.\d+)?)\s*(mio|mln|million|k|m)', text, re.IGNORECASE)
    if notional_match:
        extracted_data["entities"]["notional"] = notional_match.group()
    maturity_match = re.search(r'\b\d+Y\b', text, re.IGNORECASE)
    if maturity_match:
        extracted_data["entities"]["maturity"] = maturity_match.group()
    freq_match = re.search(r'(Quarterly|Monthly|Annually|Semi-Annually|Quaterly)', text, re.IGNORECASE)
    if freq_match:
        extracted_data["entities"]["payment_frequency"] = freq_match.group()
    bid_match = re.search(r'estr\+[0-9]+bps', text, re.IGNORECASE)
    if bid_match:
        extracted_data["entities"]["bid"] = bid_match.group()

    return extracted_data
