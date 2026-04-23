import argparse
import json
from extractors.chat_extractor import run_chat_extractor
from extractors.docx_extractor import run_docx_extractor
from extractors.pdf_extractor import run_pdf_extractor


EXTRACTORS = {
    "chat": run_chat_extractor,
    "docx": run_docx_extractor,
    "pdf": run_pdf_extractor,
}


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

    extractor = EXTRACTORS.get(args.type)
    if extractor is None:
        raise ValueError(f"Unsupported type: {args.type}")

    result = extractor(args)
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
