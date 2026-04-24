import argparse
import json
from pathlib import Path

from extractors.chat_extractor import run_chat_extractor
from extractors.docx_extractor import run_docx_extractor
from extractors.pdf_extractor import run_pdf_extractor


EXTRACTORS = {
    "chat": run_chat_extractor,
    "docx": run_docx_extractor,
    "pdf": run_pdf_extractor,
}
FILE_TYPES = {
    ".txt": "chat",
    ".docx": "docx",
    ".pdf": "pdf",
}


def detect_document_type(input_path: str) -> str:
    suffix = Path(input_path).suffix.lower()
    if suffix not in FILE_TYPES:
        raise ValueError("Unsupported file type. Only .txt, .docx, and .pdf are supported.")
    return FILE_TYPES[suffix]


def run_extraction(input_path: str, document_type: str | None = None, query: str = "") -> dict:
    doc_type = document_type or detect_document_type(input_path)
    extractor = EXTRACTORS[doc_type]

    # The extractor functions already expect an argparse-like object.
    args = argparse.Namespace(type=doc_type, input=input_path, query=query)
    return extractor(args)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        '-t', '--type',
        type = str,
        choices=['chat', 'docx', 'pdf'],
        required=True,
        help = 'indicates the type of input'
    )
    parser.add_argument(
        '-i', '--input',
        type = str,
        required=True,
        help = 'the path of the input'
    )
    args = parser.parse_args()

    result = run_extraction(args.input, args.type)
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
