from pydantic import BaseModel, Field


class UploadResponse(BaseModel):
    filename: str
    pages_processed: int
    chunks_indexed: int
    message: str


class AskRequest(BaseModel):
    question: str = Field(..., min_length=3, description="Question to ask the indexed documents")
    top_k: int = Field(default=4, ge=1, le=10)
    source_filter: str | None = Field(default=None, description="Optional PDF filename filter")


class Citation(BaseModel):
    source: str
    page: int
    snippet: str


class AskResponse(BaseModel):
    answer: str
    citations: list[Citation]


class DocumentListResponse(BaseModel):
    documents: list[str]
    total_chunks: int