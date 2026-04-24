# Global Architecture Document (GAD)

**Project:** Financial Document Reader Augmented by AI  
**Author:** Jason Slim
**Date:** April 2026

## 1. Goal

The objective of this PoC is to extract named entities from three kinds of financial documents:

- chat files (`.txt`)
- structured Word documents (`.docx`)
- verbose PDF documents (`.pdf`)

The reader must be callable through an API and also usable through a simple UI.

## 2. Architecture Choice

I chose a **format-based architecture** because the three document types have very different structures.

- **DOCX** files are structured and repetitive, so a rule-based parser is the most reliable and simplest solution.
- **Chat** files are short and semi-structured, so an open-source NER model is a good baseline, completed by regex for domain-specific patterns.
- **PDF** files are verbose and unstructured, so an LLM-based extractor is more appropriate than rigid parsing rules.

This gives a hybrid architecture where each file type is routed to the best extraction strategy instead of forcing one model to do everything.

## 3. Main Components

### 3.1 User Interface

The UI is a lightweight HTML page served by the backend. It allows the user to:

- upload one file
- optionally add a note for PDF extraction
- launch extraction
- inspect the extracted entities

### 3.2 API Layer

The backend is implemented with FastAPI.

Its role is to:

- receive the uploaded file
- validate the file type
- temporarily store the file for processing
- route it to the correct extractor
- return the result as JSON

### 3.3 Extraction Layer

The extraction layer contains three specialized modules:

- **DOCX extractor:** table-based parser for structured templates
- **Chat extractor:** spaCy NER baseline plus regex post-processing
- **PDF extractor:** LLM pipeline with structured JSON output

## 4. Current Processing Flow

1. A user uploads a file through the UI or sends it through the API.
2. The backend detects the document type from the extension.
3. The backend calls the matching extractor.
4. The extractor returns a normalized JSON response.
5. The API sends the result back to the user.

This flow is synchronous in the current PoC because the sample documents are small enough for immediate processing.

## 5. How the Architecture Can Scale Further

If the application had to move from PoC to production, I would scale it in the following way:

### 5.1 Asynchronous Processing

Large PDF files should not block the API request thread. I would introduce:

- a message broker such as Redis or RabbitMQ
- a worker layer such as Celery workers

The API would then return a `task_id`, and the client would poll for completion or receive a callback.

### 5.2 Security and Confidentiality

Because financial documents are sensitive, I would add:

- API authentication
- role-based access control
- encrypted transport
- temporary storage only
- masking of sensitive values before sending data to an external LLM when required

### 5.3 Better Model Layer

For chat extraction, I would replace the generic NER baseline with a fine-tuned financial NER model.

For PDFs, I would add a Retrieval-Augmented Generation layer for very large documents so the system can retrieve only the relevant sections before prompting the LLM.

### 5.4 Observability

For production, I would also add:

- structured logs
- request tracing
- error monitoring
- latency monitoring by document type

## 6. Conclusion

The chosen architecture is intentionally simple for the PoC but already demonstrates the correct design logic:

- use the right extraction strategy for the right document type
- expose the reader through both API and UI
- keep the code modular enough to scale later into an asynchronous and more secure enterprise solution
