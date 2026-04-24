import argparse
import json
import os
from contextlib import suppress
from pathlib import Path

from google import genai
from google.genai import types
from dotenv import load_dotenv


MODEL_NAME = "gemini-2.5-flash"
BASE_PROMPT = (
    "Extract the following from the PDF: company_name, sponsor, investor, "
    "type_of_security, pre_money_valuation, amount_of_financing, closing_date. "
    "Return concise values only. If a field is missing, return null."
)
PDF_ENTITY_SCHEMA = {
    "type": "object",
    "properties": {
        "company_name": {"type": ["string", "null"]},
        "sponsor": {"type": ["string", "null"]},
        "investor": {"type": ["string", "null"]},
        "type_of_security": {"type": ["string", "null"]},
        "pre_money_valuation": {"type": ["string", "null"]},
        "amount_of_financing": {"type": ["string", "null"]},
        "closing_date": {"type": ["string", "null"]},
    },
    "required": [
        "company_name",
        "sponsor",
        "investor",
        "type_of_security",
        "pre_money_valuation",
        "amount_of_financing",
        "closing_date",
    ],
}


def _get_api_key() -> str:
    load_dotenv()
    api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
    if api_key:
        return api_key
    raise ValueError("Set GOOGLE_API_KEY or GEMINI_API_KEY in your environment or .env file.")


def _build_prompt(query: str | None) -> str:
    if not query or not query.strip():
        return BASE_PROMPT
    return f"{BASE_PROMPT} Additional user instruction: {query.strip()}"


def run_pdf_extractor(args: argparse.Namespace) -> dict:
    path = Path(args.input)
    if not path.exists():
        raise argparse.ArgumentTypeError(f"File not found: {path}")
    if path.suffix.lower() != ".pdf":
        raise argparse.ArgumentTypeError("Input must be a .pdf file")

    client = genai.Client(api_key=_get_api_key())
    uploaded_pdf = client.files.upload(file=path)

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=[_build_prompt(getattr(args, "query", "")), uploaded_pdf],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_json_schema=PDF_ENTITY_SCHEMA,
            ),
        )
        entities = json.loads(response.text)
    finally:
        with suppress(Exception):
            client.files.delete(name=uploaded_pdf.name)

    return {"document_type": "pdf", "entities": entities}
