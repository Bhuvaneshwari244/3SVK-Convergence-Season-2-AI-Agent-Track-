from fastapi import FastAPI, HTTPException, UploadFile, File, Depends, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from typing import List
import logging

from models.database import get_db, engine, Base
from models.schemas import (
    DocumentUploadResponse, DocumentResponse, ExtractionResponse,
    ReportResponse, BatchCreate, BatchResponse, ArxivSearchRequest,
    SecFilingRequest, SearchRequest
)
from services.ingestion import IngestionService
from services.processor import ProcessorService
from config.settings import settings

# Configure logging
logging.basicConfig(level=settings.LOG_LEVEL)
logger = logging.getLogger(__name__)

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title="Document Synthesis & Analysis Agent",
    description="Multi-agent system for intelligent document processing",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure properly in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: dict = {}

    async def connect(self, document_id: str, websocket: WebSocket):
        await websocket.accept()
        if document_id not in self.active_connections:
            self.active_connections[document_id] = []
        self.active_connections[document_id].append(websocket)

    def disconnect(self, document_id: str, websocket: WebSocket):
        if document_id in self.active_connections:
            self.active_connections[document_id].remove(websocket)

    async def send_update(self, document_id: str, message: dict):
        if document_id in self.active_connections:
            for connection in self.active_connections[document_id]:
                try:
                    await connection.send_json(message)
                except:
                    pass


manager = ConnectionManager()


# Health check endpoint
@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "document-synthesis-agent"}


# Document upload endpoint
@app.post("/api/v1/documents/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Upload a document for processing."""
    try:
        ingestion_service = IngestionService(db)
        document = await ingestion_service.ingest_file(file)
        
        # Queue document for processing
        processor_service = ProcessorService(db, manager)
        await processor_service.queue_document(document.id)
        
        return DocumentUploadResponse(
            document_id=document.id,
            status="queued",
            message="Document uploaded successfully and queued for processing"
        )
    except Exception as e:
        logger.error(f"Error uploading document: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# Get document status
@app.get("/api/v1/documents/{document_id}", response_model=DocumentResponse)
async def get_document(document_id: str, db: Session = Depends(get_db)):
    """Get document processing status and details."""
    try:
        from models.database import Document
        from uuid import UUID
        
        doc = db.query(Document).filter(Document.id == UUID(document_id)).first()
        if not doc:
            raise HTTPException(status_code=404, detail="Document not found")
        
        return doc
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid document ID format")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving document: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# Get extraction results
@app.get("/api/v1/documents/{document_id}/extract", response_model=ExtractionResponse)
async def get_extraction(document_id: str, db: Session = Depends(get_db)):
    """Get extraction results for a document."""
    try:
        from models.database import Extraction
        from models.schemas import ExtractionResult
        from uuid import UUID
        
        extraction = db.query(Extraction).filter(
            Extraction.document_id == UUID(document_id)
        ).first()
        
        if not extraction:
            raise HTTPException(status_code=404, detail="Extraction results not found")
        
        # Convert database model to response schema
        extraction_result = ExtractionResult(
            entities=extraction.entities or [],
            structure=extraction.structure or {},
            financial_data=extraction.financial_data,
            legal_clauses=extraction.legal_clauses or [],
            citations=extraction.citations or [],
            metadata=extraction.metadata or {},
            confidence_score=extraction.confidence_score or 0.0
        )
        
        return ExtractionResponse(
            document_id=extraction.document_id,
            extraction=extraction_result,
            created_at=extraction.created_at
        )
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid document ID format")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving extraction: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# Get synthesis report
@app.get("/api/v1/documents/{document_id}/report", response_model=ReportResponse)
async def get_report(document_id: str, db: Session = Depends(get_db)):
    """Get synthesis report for document(s)."""
    try:
        from models.database import SynthesisResult as DBSynthesisResult
        from models.schemas import SynthesisResult
        from uuid import UUID
        
        # Find synthesis result containing this document
        synthesis = db.query(DBSynthesisResult).filter(
            DBSynthesisResult.document_ids.contains([UUID(document_id)])
        ).first()
        
        if not synthesis:
            raise HTTPException(status_code=404, detail="Synthesis report not found")
        
        synthesis_result = SynthesisResult(
            executive_summary=synthesis.executive_summary or "",
            key_findings=synthesis.key_findings or [],
            analysis=synthesis.analysis or {},
            data_tables=synthesis.data_tables or [],
            recommendations=synthesis.recommendations or [],
            sources=synthesis.sources or [],
            confidence_score=synthesis.confidence_score or 0.0
        )
        
        return ReportResponse(
            synthesis_id=synthesis.id,
            document_ids=synthesis.document_ids,
            synthesis=synthesis_result,
            report_text=synthesis.report_text or "",
            report_format=synthesis.report_format or "json",
            created_at=synthesis.created_at
        )
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid document ID format")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving report: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# Search documents
@app.post("/api/v1/documents/search")
async def search_documents(request: SearchRequest, db: Session = Depends(get_db)):
    """Search for documents by query."""
    try:
        from models.database import Document
        
        query = db.query(Document)
        
        # Apply filters
        if request.document_type:
            query = query.filter(Document.source_type == request.document_type)
        if request.status:
            query = query.filter(Document.status == request.status.value)
        
        # Apply text search on filename
        if request.query:
            query = query.filter(Document.original_filename.ilike(f"%{request.query}%"))
        
        # Get total count
        total = query.count()
        
        # Apply pagination
        documents = query.offset(request.offset).limit(request.limit).all()
        
        return {
            "total": total,
            "results": [DocumentResponse.model_validate(doc) for doc in documents],
            "offset": request.offset,
            "limit": request.limit
        }
    except Exception as e:
        logger.error(f"Error searching documents: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# arXiv integration
@app.post("/api/v1/sources/arxiv")
async def fetch_arxiv_papers(request: ArxivSearchRequest, db: Session = Depends(get_db)):
    """Fetch papers from arXiv."""
    try:
        ingestion_service = IngestionService(db)
        documents = await ingestion_service.ingest_from_arxiv(
            query=request.query,
            max_results=request.max_results
        )
        
        # Queue all documents for processing
        processor_service = ProcessorService(db, manager)
        for doc in documents:
            await processor_service.queue_document(doc.id)
        
        return {
            "message": f"Fetched {len(documents)} papers from arXiv",
            "document_ids": [str(doc.id) for doc in documents]
        }
    except Exception as e:
        logger.error(f"Error fetching arXiv papers: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# SEC EDGAR integration
@app.post("/api/v1/sources/sec")
async def fetch_sec_filing(request: SecFilingRequest, db: Session = Depends(get_db)):
    """Fetch SEC filings."""
    try:
        ingestion_service = IngestionService(db)
        document = await ingestion_service.ingest_from_sec(
            ticker=request.ticker,
            form_type=request.form_type
        )
        
        # Queue document for processing
        processor_service = ProcessorService(db, manager)
        await processor_service.queue_document(document.id)
        
        return DocumentUploadResponse(
            document_id=document.id,
            status="queued",
            message=f"Fetched {request.form_type} filing for {request.ticker}"
        )
    except Exception as e:
        logger.error(f"Error fetching SEC filing: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# Batch processing
@app.post("/api/v1/batches", response_model=BatchResponse)
async def create_batch(batch_create: BatchCreate, db: Session = Depends(get_db)):
    """Create a batch processing job."""
    try:
        from models.database import Batch
        import uuid
        
        batch = Batch(
            id=uuid.uuid4(),
            name=batch_create.name,
            document_ids=batch_create.document_ids,
            status="queued",
            total=len(batch_create.document_ids),
            progress=0
        )
        db.add(batch)
        db.commit()
        db.refresh(batch)
        
        # Queue batch for processing
        processor_service = ProcessorService(db, manager)
        await processor_service.queue_batch(batch.id)
        
        return batch
    except Exception as e:
        logger.error(f"Error creating batch: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# Get batch status
@app.get("/api/v1/batches/{batch_id}", response_model=BatchResponse)
async def get_batch(batch_id: str, db: Session = Depends(get_db)):
    """Get batch processing status."""
    try:
        from models.database import Batch
        from uuid import UUID
        
        batch = db.query(Batch).filter(Batch.id == UUID(batch_id)).first()
        if not batch:
            raise HTTPException(status_code=404, detail="Batch not found")
        
        return batch
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid batch ID format")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving batch: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# WebSocket for real-time updates
@app.websocket("/ws/documents/{document_id}")
async def websocket_endpoint(websocket: WebSocket, document_id: str):
    await manager.connect(document_id, websocket)
    try:
        while True:
            # Keep connection alive
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(document_id, websocket)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=True
    )
