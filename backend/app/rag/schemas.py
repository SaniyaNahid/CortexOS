from uuid import UUID

from pydantic import BaseModel


class RAGQuery(BaseModel):
    query: str
    limit: int = 5


class RAGContext(BaseModel):
    chunk_id: UUID
    document_id: UUID
    chunk_index: int
    content: str


class RAGAnswer(BaseModel):
    answer: str