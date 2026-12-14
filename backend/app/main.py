import os
import shutil
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .ingestion import extract_and_chunk_pdf
from .models import AskRequest, AskResponse, DocumentListResponse, UploadResponse
from .rag_chain import generate_grounded_answer
from .vector_store import (
    add_chunks_to_db,
    clear_database,
    list_indexed_documents,
    search_similar_chunks,
)

app = FastAPI(
    title="Enterprise Document Q&A & Citation Engine",
    description="RAG web application powered by FastAPI, ChromaDB, and Gemini.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "./backend/uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@app.get("/api/health")
async def health_check():
    return {"status": "ok"}


@app.get("/api/documents", response_model=DocumentListResponse)
async def get_documents():
    docs, total_chunks = list_indexed_documents()
    return DocumentListResponse(documents=docs, total_chunks=total_chunks)


@app.post("/api/upload", response_model=UploadResponse)
async def upload_document(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    safe_filename = os.path.basename(file.filename)
    file_path = os.path.join(UPLOAD_DIR, safe_filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    chunks, page_count = extract_and_chunk_pdf(file_path, safe_filename)
    if not chunks:
        raise HTTPException(
            status_code=422,
            detail="Could not extract readable text from this PDF (it may be a scanned image).",
        )

    add_chunks_to_db(chunks)

    return UploadResponse(
        filename=safe_filename,
        pages_processed=page_count,
        chunks_indexed=len(chunks),
        message=f"Indexed {page_count} pages ({len(chunks)} chunks).",
    )


@app.post("/api/ask", response_model=AskResponse)
async def ask_question(payload: AskRequest):
    try:
        matches = search_similar_chunks(
            query=payload.question,
            top_k=payload.top_k,
            source_filter=payload.source_filter or None,
        )
        answer, citations = generate_grounded_answer(payload.question, matches)
        return AskResponse(answer=answer, citations=citations)
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"RAG pipeline error: {exc}") from exc


@app.delete("/api/documents")
async def reset_documents():
    clear_database()
    for fname in os.listdir(UPLOAD_DIR):
        fpath = os.path.join(UPLOAD_DIR, fname)
        if os.path.isfile(fpath):
            os.remove(fpath)
    return {"message": "All indexed documents cleared."}


# Mount static frontend at root (must stay at the bottom)
app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")