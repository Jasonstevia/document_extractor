# Global Methodology Document (GMD)

**Project:** Entity Extraction and LLM Pipeline Methodology  
**Author:** Jason Slim 
**Date:** April 2026

## 1. Goal

This document explains the methodology used to extract financial entities from the three document families in the PoC:

- short chat text
- structured DOCX files
- verbose PDF files

The main idea is simple: while we can just use an multimodal LLM API for every document type its often cheaper and faster to classify the structure into different categories.

## 2. Chat Methodology - Open-Source NER Model

For chat files, I used an open-source spaCy model as the baseline NER engine.
The assignment explicitly asks for an overview of how to run a general-purpose NER model. spaCy is a good PoC choice because:

- it is lightweight
- easy to install and run
- easy to explain in an interview
- good enough to demonstrate the NER workflow

### Current PoC approach

The current chat pipeline is:

1. load the text file
2. run spaCy NER on the content
3. keep the raw detected entities
4. complete the result with regex rules for financial patterns such as:
   - ISIN
   - notional
   - maturity
   - bid / offer

### Why regex was added

Generic NER models do not reliably detect domain-specific values such as:

- ISIN codes
- trader shorthand
- bid / offer expressions
- product underlyings

So for the PoC, regex is used as a practical improvement on top of the open-source model.

## 3. How I Would Improve the Chat NER Model

For a production version, I would fine-tune a domain-specific NER model.

### Fine-tuning steps

1. Collect historical chat samples.
2. Annotate domain-specific labels such as:
   - COUNTERPARTY
   - ISIN
   - NOTIONAL
   - UNDERLYING
   - MATURITY
   - BID
   - OFFER
3. Start from a pre-trained model instead of training from scratch.
4. Fine-tune the model on the annotated dataset.
5. Evaluate it using precision, recall, and F1-score.

### Why this matters

This would make the model much more robust than a generic spaCy baseline and reduce dependence on brittle regex rules.

## 4. DOCX Methodology - Rule-Based Parser

For DOCX files, I chose a rule-based parser instead of a model because it's fairly easy to extract the data from a docx file, they are usually structured like templates.The relevant values are usually inside tables with stable labels such as:

- Party A
- Initial Valuation Date
- Notional Amount
- Barrier

Because of this regular structure, a parser is:

- faster
- easier to debug
- more reliable than running a model unnecessarily

### Current PoC approach

1. Open the DOCX file with `python-docx`.
2. Read the tables row by row.
3. Normalize the left-column field names.
4. Map them to normalized entity keys.
5. Return the values as JSON.

## 5. PDF Methodology - LLM Pipeline

For PDF files, I chose to use Gemini 2.5 flash API KEY, its multimodal, it has a 1M context limit, a generous 250RPD on the free tier and its very fast.
PDF term sheets are much more verbose and less structured than the DOCX template. Important information may appear inside long paragraphs, so a strict rule-based parser would be fragile.

### Current PoC approach

1. Load the API key from `.env`.
2. Upload the PDF to the LLM client.
3. Send a focused prompt asking for only the target fields.
4. Enforce a JSON response schema.
5. Parse the result and return structured entities.

### Why structured JSON output is important

Without output constraints, an LLM may return free text. For an extraction use case, that is risky because:

- the output becomes harder to parse
- the response may contain extra text
- the system becomes more fragile

That is why the PoC requests structured JSON only.

### Future RAG approach

While i am not a fan of RAG implementation especially with access to models with a huge context window, a typical RAG store/retrieval would include:
1. Extract text from the PDF.
2. Split the document into chunks.
3. Create embeddings for each chunk.
4. Store the embeddings in a vector database.
5. Retrieve only the relevant chunks for a query.
6. Send those chunks to the LLM instead of the entire document.

### Why this helps

RAG improves:

- scalability for long documents
- cost control
- focus of the prompt
- extraction quality when the document is very large

## 7. Conclusion

The methodology is hybrid by design:

- **DOCX** -> rule-based parser because the structure is regular
- **Chat** -> open-source NER model because the text is short and noisy
- **PDF** -> LLM because the content is long and unstructured

