# Enterprise Document Q&A & Citation Engine (RAG)

A full-stack Retrieval-Augmented Generation (RAG) web application built with **FastAPI**, **ChromaDB**, **PyMuPDF**, and **Gemini 2.5 Flash**. Users can upload multi-page PDF documents, filter queries by document scope, and receive strictly grounded answers with page-level source citations.

## Key Features
- **Page-Aware PDF Ingestion:** Extracts text per page using PyMuPDF and applies overlapping chunking (`750` chars, `120` overlap) to preserve cross-boundary context.
- **Persistent Vector Search:** Stores dense embeddings (`all-MiniLM-L6-v2`) and metadata in ChromaDB using cosine similarity.
- **Document Scoping:** Filter retrieval to a single uploaded PDF or query across the entire knowledge base.
- **Hallucination Guardrails & Citations:** Enforces strict context-only prompting and returns exact `(Source, Page)` cards alongside every answer.
- **Single-Service Deployment:** FastAPI serves both REST endpoints (`/docs` Swagger UI) and the static frontend, packaged with Docker.

## Quickstart (Local)
1. Clone the repository and create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Windows: .\venv\Scripts\Activate.ps1
   pip install -r requirements.txt