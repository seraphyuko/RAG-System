from uuid import UUID
from pydantic import BaseModel, Field

class IngestResponse(BaseModel):
    document_id: UUID
    filename: str
    chunks_indexed: int
    deduplicated: bool = False

class QueryRequest(BaseModel):
    question: str = Field(..., min_length=3, max_length=2000)
    tenant_id: str = "default"
    top_k: int = Field(default=5, ge=1, le=20)
    document_ids: list[UUID] | None = None

class Citation(BaseModel):
    document_id: UUID
    filename: str
    page_number: int | None
    chunk_index: int
    similarity: float
    excerpt: str

class QueryResponse(BaseModel):
    answer: str
    citations: list[Citation]