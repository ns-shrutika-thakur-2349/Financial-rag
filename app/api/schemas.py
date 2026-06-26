from pydantic import BaseModel
from typing import Optional, List


class QueryRequest(BaseModel):
    question: str
    top_k: Optional[int] = 5

    company: Optional[str] = None
    document_type: Optional[str] = None

    class Config:
        json_schema_extra = {
            "example": {
                "question": "What is Apple's revenue?",
                "top_k": 5,
                "company": "Apple",
                "document_type": "10-K"
            }
        }


class DocumentSource(BaseModel):
    company: str
    document_type: str
    source_file: str


class QueryResponse(BaseModel):
    question: str
    answer: str
    sources: List[DocumentSource]

    class Config:
        json_schema_extra = {
            "example": {
                "question": "What is Apple's revenue?",
                "answer": "Apple's revenue in 2023...",
                "sources": [
                    {
                        "company": "Apple",
                        "document_type": "10-K",
                        "source_file": "data/raw/apple_10k.pdf"
                    }
                ]
            }
        }


class IngestRequest(BaseModel):
    company: str
    document_type: str
    file_path: str

    class Config:
        json_schema_extra = {
            "example": {
                "company": "Apple",
                "document_type": "10-K",
                "file_path": "data/raw/apple_10k.pdf"
            }
        }


class IngestResponse(BaseModel):
    status: str
    message: str
    chunks_created: int

    class Config:
        json_schema_extra = {
            "example": {
                "status": "success",
                "message": "Document ingested successfully",
                "chunks_created": 150
            }
        }


class HealthResponse(BaseModel):
    status: str
    total_documents: int

    class Config:
        json_schema_extra = {
            "example": {
                "status": "healthy",
                "total_documents": 1000
            }
        }


class ErrorResponse(BaseModel):
    error: str
    detail: str


class UploadResponse(BaseModel):
    status: str
    message: str
    filename: str
    file_path: str

    class Config:
        json_schema_extra = {
            "example": {
                "status": "success",
                "message": "File uploaded successfully",
                "filename": "apple_10k.pdf",
                "file_path": "data/raw/apple_10k.pdf"
            }
        }


class TriggerIngestionRequest(BaseModel):
    company: str
    document_type: str
    filename: str

    class Config:
        json_schema_extra = {
            "example": {
                "company": "Apple",
                "document_type": "10-K",
                "filename": "apple_10k.pdf"
            }
        }


class DocumentMetadata(BaseModel):
    id: str
    company: str
    document_type: str
    source_file: str
    chunk_id: int
    ingested_at: str

    class Config:
        json_schema_extra = {
            "example": {
                "id": "uuid-12345",
                "company": "Apple",
                "document_type": "10-K",
                "source_file": "data/raw/apple_10k.pdf",
                "chunk_id": 0,
                "ingested_at": "2026-06-17T10:30:00"
            }
        }


class DocumentSummary(BaseModel):
    company: str
    document_type: str
    source_file: str
    ingested_at: str | None = None
    chunk_count: int

    class Config:
        json_schema_extra = {
            "example": {
                "company": "Apple",
                "document_type": "10-K",
                "source_file": "Apple.pdf",
                "ingested_at": "2026-06-17T10:30:00",
                "chunk_count": 2025
            }
        }


class ListDocumentsResponse(BaseModel):
    status: str
    total_documents: int
    documents: List[DocumentSummary]

    class Config:
        json_schema_extra = {
            "example": {
                "status": "success",
                "total_documents": 1,
                "documents": [
                    {
                        "company": "Apple",
                        "document_type": "10-K",
                        "source_file": "Apple.pdf",
                        "ingested_at": "2026-06-17T10:30:00",
                        "chunk_count": 2025
                    }
                ]
            }
        }


class ContextRequest(BaseModel):
    question: str
    top_k: Optional[int] = 5

    company: Optional[str] = None
    document_type: Optional[str] = None

    class Config:
        json_schema_extra = {
            "example": {
                "question": "What is Apple's revenue?",
                "top_k": 5
            }
        }


class ContextItem(BaseModel):
    content: str
    metadata: DocumentMetadata


class ContextResponse(BaseModel):
    question: str
    context_count: int
    contexts: List[ContextItem]

    class Config:
        json_schema_extra = {
            "example": {
                "question": "What is Apple's revenue?",
                "context_count": 3,
                "contexts": [
                    {
                        "content": "Document content...",
                        "metadata": {
                            "id": "uuid-12345",
                            "company": "Apple",
                            "document_type": "10-K",
                            "source_file": "data/raw/apple_10k.pdf",
                            "chunk_id": 0,
                            "ingested_at": "2026-06-17T10:30:00"
                        }
                    }
                ]
            }
        }