# ADOR - Financial Document Reader

ADOR is a Proof of Concept for AI-augmented financial document reading. It extracts named entities from three input types:

- `TXT` chat messages using an open-source NER baseline plus targeted post-processing
- `DOCX` structured term sheets using a rule-based parser
- `PDF` verbose documents using an LLM-based extraction pipeline

The project includes:

- a command-line entry point
- a FastAPI backend
- a simple browser UI for interviewer demos
- the requested written deliverables in `docs/`

## Project Structure

```text
document_extractor/
|-- docs/
|   |-- Global_Architecture_Document_GAD.md
|   `-- Global_Methodology_Document_GMD.md
|-- extractors/
|   |-- __init__.py
|   |-- chat_extractor.py
|   |-- docx_extractor.py
|   `-- pdf_extractor.py
|-- api.py                               FastAPI app and UI entry point
|-- index.html                           Browser UI
|-- main.py                              Shared extraction entry point
|-- requirements.txt
`-- README.md
```

## Setup

Create a virtual environment, install dependencies, and provide an API key for the PDF extractor:

```powershell
python -m venv .venv
.\.venv\Scripts\activate
python -m pip install -r requirements.txt
```

Create a `.env` file in the project root with one of:

```env
GOOGLE_API_KEY=your_key_here
```

or

```env
GEMINI_API_KEY=your_key_here
```

## Run the CLI

```powershell
.\.venv\Scripts\python main.py -t chat -i "ADOR - Data\FR001400QV82_AVMAFC_30Jun2028.txt"
.\.venv\Scripts\python main.py -t docx -i "ADOR - Data\ZF4894_ALV_07Aug2026_physical.docx"
.\.venv\Scripts\python main.py -t pdf -i "ADOR - Data\BankABC_TermSheet_Template.pdf"
```

## Run the API and UI

```powershell
.\.venv\Scripts\python api.py
```

Then open:

```text
http://127.0.0.1:8000
```

## API Endpoints

- `GET /` serves the demo UI
- `GET /health` returns a simple health check
- `POST /extract` accepts:
  - `file`: one uploaded `.txt`, `.docx`, or `.pdf`
  - `query`: optional note used by the PDF extractor

Example response shape:

```json
{
  "filename": "BankABC_TermSheet_Template.pdf",
  "document_type": "pdf",
  "entities": {
    "company_name": "XX Technologies Private Limited",
    "sponsor": "XX",
    "investor": "Infuse Capital"
  },
  "raw_output": null
}
```

## Notes

- The current chat extractor is still a PoC. It combines spaCy with deterministic regex rules to better match the sample expected output.
- The current PDF extractor is intentionally schema-constrained to return JSON for a small set of fields suitable for demo purposes.
- The written submission documents are available in `docs/`.
