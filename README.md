# DocuMind AI — Intelligent Data Operations

FastAPI backend and lightweight UI demonstrating structured extraction from unstructured business documents (invoices, transcripts, reports) using Google Gemini and strict Pydantic schemas.

## Features
- Structured Extraction into strict JSON (Summary, Entities, Financials, Action items)
- Dynamic bilingual support (CZ / EN)
- Interactive context-aware Q&A
- Copy and export payload functionality

## Quickstart
1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Set your `GEMINI_API_KEY` in `.env`
4. Run server: `python main.py`
5. Open `http://127.0.0.1:8000`