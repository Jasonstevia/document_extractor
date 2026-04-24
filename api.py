import argparse
import json
import tempfile
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, Response

from main import FILE_TYPES, run_extraction


BASE_DIR = Path(__file__).resolve().parent
ALLOWED_SUFFIXES = set(FILE_TYPES)
INDEX_PATH = BASE_DIR / "index.html"

app = FastAPI(title="ADOR API", version="1.0.0")


def _build_raw_output(result: dict) -> str | None:
    raw_output = result.get("ner_raw_output")
    if raw_output is None:
        return None
    return json.dumps(raw_output, indent=2)


@app.get("/")
async def read_index() -> FileResponse:
    return FileResponse(INDEX_PATH)


@app.get("/favicon.ico", include_in_schema=False)
async def favicon() -> Response:
    return Response(status_code=204)


@app.get("/health")
async def healthcheck() -> dict:
    return {"status": "ok"}


@app.post("/extract")
async def extract(
    file: UploadFile = File(...),
    query: str = Form(""),
) -> dict:
    filename = file.filename or "uploaded_file"
    suffix = Path(filename).suffix.lower()
    if suffix not in ALLOWED_SUFFIXES:
        supported = ", ".join(sorted(ALLOWED_SUFFIXES))
        raise HTTPException(status_code=400, detail=f"Unsupported file type. Supported types: {supported}.")

    contents = await file.read()
    if not contents:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(contents)
            tmp_path = Path(tmp.name)

        result = run_extraction(str(tmp_path), query=query)
        return {
            "filename": filename,
            "document_type": result.get("document_type", FILE_TYPES[suffix]),
            "entities": result.get("entities", {}),
            "raw_output": _build_raw_output(result),
        }
    except (ValueError, argparse.ArgumentTypeError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    finally:
        await file.close()
        if tmp_path and tmp_path.exists():
            tmp_path.unlink(missing_ok=True)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("api:app", host="127.0.0.1", port=8000, reload=False)
