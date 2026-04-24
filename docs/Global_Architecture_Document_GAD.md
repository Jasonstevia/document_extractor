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

## 5. Target Product Objective

Although this assignment focuses only on Named Entity Recognition, the architecture is designed so the final product can evolve into a broader document intelligence platform.

The final product will be able to:

- classify documents
- summarize documents
- discover predefined topics
- recognize named entities
- answer questions related to the provided document

This is why the architecture separates the UI, API layer, and extraction engines. That separation makes it possible to keep the current NER feature as one module while later adding new AI capabilities without redesigning the whole system.

In other words, the current PoC is only the NER slice of a larger product vision.

## 6. Interaction with the CMI Information System

The document reader is designed to act as a modular service inside the wider CMI Information System.

It can be invoked through two main channels:

- **UI channel:** an end user uploads a document from the browser and visually inspects the extracted result
- **API channel:** an upstream internal system sends a document programmatically and receives normalized JSON in return

This means the reader can serve both human users and other CMI applications without changing the extraction logic itself.

## 7. Synchronous and Asynchronous Processing

The architecture supports both synchronous and asynchronous processing depending on document complexity.

- **Synchronous processing:** suitable for short chat files, structured DOCX files, and small PDFs where the result can be returned immediately
- **Asynchronous processing:** more appropriate for large or expensive PDF workloads, where the API would return a `task_id` and background workers would process the file separately

For this PoC, the implementation is synchronous because the provided sample files are small enough to process directly. In a larger production setup, a message broker and worker layer would be added for heavy documents.

## 8. Confidentiality and Security

Because financial documents can be highly sensitive, the production architecture should include basic security controls.

- temporary storage only during extraction
- authenticated API access
- role-based authorization
- encrypted transport
- masking or redaction of sensitive values before calling an external LLM when required by policy

These controls are important because the system may process confidential counterparties, notionals, and transaction terms.

## 9. Conclusion

The chosen architecture is intentionally simple for the PoC but already demonstrates the correct design logic:

- use the right extraction strategy for the right document type
- expose the reader through both API and UI
- keep the code modular enough to grow later into a wider document intelligence product
