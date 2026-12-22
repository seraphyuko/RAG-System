# Enterprise Document Q&A RAG API

A production-style Retrieval-Augmented Generation (RAG) backend built with **FastAPI**, **PostgreSQL (`pgvector`)**, and the **Google Gemini API**. Supports multi-tenant PDF ingestion, vector similarity search, and grounded answers with inline source citations.

## Features

- **PDF Ingestion (`POST /documents/ingest`)**: Extracts text page-by-page, chunks content, generates embeddings via `gemini-embedding-001`, and stores vectors in PostgreSQL using `pgvector`.
- **Semantic Q&A (`POST /query`)**: Embeds user questions, retrieves the most relevant chunks scoped by `tenant_id` (and optional `document_ids`), and generates grounded answers using `gemini-3.5-flash-lite`.
- **Inline Citations**: Every response includes structured citations with `document_id`, `filename`, `page_number`, `chunk_index`, cosine `similarity` score, and text `excerpt`.
- **Multi-Tenant Ready**: Logical isolation via `tenant_id`.
- **Zero-Docker Local Setup**: Runs natively on Windows/Linux/macOS with local PostgreSQL + `pgvector`.

## Tech Stack

- **API Framework**: FastAPI, Uvicorn, Pydantic
- **Vector Database**: PostgreSQL with `pgvector`
- **LLM & Embeddings**: Google GenAI SDK (`gemini-3.5-flash-lite` & `gemini-embedding-001`)
- **PDF Processing**: PyPDF / ReportLab (for sample generation)

## Getting Started

### 1. Prerequisites

- Python 3.11+
- PostgreSQL with the `pgvector` extension enabled on your target database (e.g., `ragdb`)
- A Google Gemini API key from [Google AI Studio](https://aistudio.google.com/)

### 2. Clone & Install Dependencies

```bash
git clone [https://github.com/seraphyuko/RAG-System.git](https://github.com/seraphyuko/RAG-System.git)
cd RAG-System

python -m venv .venv
# Windows (PowerShell):
.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt

### 3. Configure Environment Variables
.env and fill in your credentials

### 4. Run the Server
uvicorn app.main:app --reload --port 8000
Interactive Swagger UI is available at: http://127.0.0.1:8000/docs

API Usage
### 1. Ingest a PDF (POST /documents/ingest)
curl -X POST "[http://127.0.0.1:8000/documents/ingest](http://127.0.0.1:8000/documents/ingest)" \
  -F "file=@company_policy_sample.pdf;type=application/pdf" \
  -F "tenant_id=default"

### 2. Query Indexed Documents (POST /query)
Powershell
Invoke-RestMethod -Uri "[http://127.0.0.1:8000/query](http://127.0.0.1:8000/query)" `
  -Method Post `
  -ContentType "application/json" `
  -Body '{"question":"How much is the home office setup stipend and what is the submission deadline?","tenant_id":"default","top_k":5}' | ConvertTo-Json -Depth 5

### Sample Response:
{
  "answer": "Eligible remote employees receive a one-time home office setup allowance of $750 USD (or equivalent in THB), and receipts must be submitted via the Finance Portal within 30 days of purchase [sample.pdf, p. 1].",
  "citations": [
    {
      "document_id": "d23c3f84-e7a4-48c1-8f4c-f24b23ace336",
      "filename": "sample.pdf",
      "page_number": 1,
      "chunk_index": 0,
      "similarity": 0.6266,
      "excerpt": "NovaTech Systems - Remote Work & Expense Policy (2026)..."
    }
  ]
}



