"""Pydantic models for API requests and responses."""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List


class UploadResponse(BaseModel):
    """Response model for file upload."""
    file_id: str
    filename: str
    file_type: str
    chunks_created: int
    processing_time: float
    status: str
    message: str = "File processed and indexed successfully"


class QueryRequest(BaseModel):
    """Request model for querying."""
    question: str = Field(..., description="The question to ask")
    file_id: Optional[str] = Field(None, description="Optional file_id to limit search to specific document")
    top_k: int = Field(default=5, ge=1, le=20, description="Number of relevant chunks to retrieve")
    image_base64: Optional[str] = Field(None, description="Optional base64 encoded image for OCR")


class ContextChunk(BaseModel):
    """Model for a context chunk in the response."""
    text: str
    source: str
    page: Optional[int] = None
    score: float


class QueryMetadata(BaseModel):
    """Metadata about query processing."""
    model: str
    tokens_used: int
    processing_time: float
    chunks_retrieved: int
    sources: List[Dict[str, Any]]


class QueryResponse(BaseModel):
    """Response model for queries."""
    answer: str
    context: List[ContextChunk]
    metadata: QueryMetadata


class FileInfo(BaseModel):
    """Information about an uploaded file."""
    file_id: str
    filename: str
    file_type: str
    file_size: int
    chunks_count: int
    processed_at: float
    custom_metadata: Dict[str, Any]


class FileListResponse(BaseModel):
    """Response model for file listing."""
    files: List[FileInfo]
    total_files: int


class DeleteResponse(BaseModel):
    """Response model for file deletion."""
    file_id: str
    status: str
    message: str


class HealthResponse(BaseModel):
    """Response model for health check."""
    status: str
    version: str
    vector_store_stats: Dict[str, Any]


class ErrorResponse(BaseModel):
    """Error response model."""
    error: str
    detail: Optional[str] = None
