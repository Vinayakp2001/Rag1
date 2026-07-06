from dataclasses import dataclass, field
from typing import Any
from pydantic import BaseModel


# --- Core ingestion data model ---

@dataclass
class Document:
    doc_id: str
    content: str
    source: str
    doc_type: str  # pdf | csv | json
    metadata: dict[str, Any] = field(default_factory=dict)
    allowed_roles: list[str] = field(default_factory=list)


# --- API response models ---

class Citation(BaseModel):
    source: str
    doc_type: str
    excerpt: str


class ChunkReference(BaseModel):
    chunk_id: str
    source: str
    score: float


class QueryRequest(BaseModel):
    query: str
    token: str  # JWT


class QueryResponse(BaseModel):
    answer: str
    citations: list[Citation]
    confidence: float
    retrieved_chunks: list[ChunkReference]


class IngestRequest(BaseModel):
    allowed_roles: list[str]
