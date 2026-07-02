from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
from datetime import datetime
from uuid import UUID
from enum import Enum


class DocumentStatus(str, Enum):
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class SourceType(str, Enum):
    UPLOAD = "upload"
    URL = "url"
    ARXIV = "arxiv"
    SEC_EDGAR = "sec_edgar"
    COURT_LISTENER = "court_listener"


class Entity(BaseModel):
    type: str
    text: str
    confidence: float
    start_pos: Optional[int] = None
    end_pos: Optional[int] = None


class DocumentStructure(BaseModel):
    sections: List[Dict[str, Any]] = []
    tables: List[Dict[str, Any]] = []
    lists: List[Dict[str, Any]] = []


class FinancialData(BaseModel):
    revenue: Optional[float] = None
    expenses: Optional[float] = None
    profit: Optional[float] = None
    currency: str = "USD"
    metrics: Dict[str, Any] = {}


class ExtractionResult(BaseModel):
    entities: List[Entity] = []
    structure: DocumentStructure = DocumentStructure()
    financial_data: Optional[FinancialData] = None
    legal_clauses: List[Dict[str, Any]] = []
    citations: List[Dict[str, Any]] = []
    metadata: Dict[str, Any] = {}
    confidence_score: float


class SynthesisResult(BaseModel):
    executive_summary: str
    key_findings: List[str] = []
    analysis: Dict[str, Any] = {}
    data_tables: List[Dict[str, Any]] = []
    recommendations: List[str] = []
    sources: List[Dict[str, Any]] = []
    confidence_score: float


class DocumentCreate(BaseModel):
    source_type: SourceType
    source_url: Optional[str] = None
    original_filename: Optional[str] = None


class DocumentResponse(BaseModel):
    id: UUID
    source_type: str
    source_url: Optional[str] = None
    original_filename: Optional[str] = None
    file_hash: str
    content_type: Optional[str] = None
    status: DocumentStatus
    error_message: Optional[str] = None
    created_at: datetime
    processed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class DocumentUploadResponse(BaseModel):
    document_id: UUID
    status: str
    message: str


class ExtractionResponse(BaseModel):
    document_id: UUID
    extraction: ExtractionResult
    created_at: datetime


class ReportResponse(BaseModel):
    synthesis_id: UUID
    document_ids: List[UUID]
    synthesis: SynthesisResult
    report_text: str
    report_format: str
    created_at: datetime


class BatchCreate(BaseModel):
    name: Optional[str] = None
    document_ids: List[UUID]


class BatchResponse(BaseModel):
    id: UUID
    name: Optional[str] = None
    document_ids: List[UUID]
    status: str
    progress: int
    total: int
    created_at: datetime
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ArxivSearchRequest(BaseModel):
    query: str
    max_results: int = Field(default=10, le=100)


class SecFilingRequest(BaseModel):
    ticker: str
    form_type: str = "10-K"


class SearchRequest(BaseModel):
    query: str
    document_type: Optional[str] = None
    status: Optional[DocumentStatus] = None
    limit: int = Field(default=20, le=100)
    offset: int = Field(default=0, ge=0)


class StatusUpdate(BaseModel):
    document_id: UUID
    status: DocumentStatus
    progress: int = 0
    message: Optional[str] = None
