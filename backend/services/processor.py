import logging
import asyncio
from typing import Optional
from sqlalchemy.orm import Session
from uuid import UUID

from models.database import Document, Extraction, SynthesisResult as DBSynthesisResult, AuditLog, Batch
from agents.extractor import ExtractorAgent
from agents.synthesizer import SynthesisAgent
from services.integrity import IntegrityService

logger = logging.getLogger(__name__)


class ProcessorService:
    def __init__(self, db: Session, connection_manager=None):
        self.db = db
        self.connection_manager = connection_manager
        self.extractor = ExtractorAgent()
        self.synthesizer = SynthesisAgent()
        self.integrity = IntegrityService(db)

    async def send_status_update(self, document_id: str, status: str, progress: int = 0, message: str = ""):
        """Send status update via WebSocket."""
        if self.connection_manager:
            await self.connection_manager.send_update(
                document_id,
                {
                    "status": status,
                    "progress": progress,
                    "message": message
                }
            )

    async def process_document(self, document_id: UUID):
        """Process a single document through extraction."""
        try:
            # Get document
            document = self.db.query(Document).filter(Document.id == document_id).first()
            if not document:
                logger.error(f"Document not found: {document_id}")
                return
            
            logger.info(f"Processing document: {document_id}")
            
            # Update status
            document.status = "processing"
            self.db.commit()
            await self.send_status_update(str(document_id), "processing", 10, "Starting extraction...")
            
            # Create audit log
            self.integrity.create_audit_log(
                document_id=document_id,
                operation="start_processing",
                agent="processor",
                status="success"
            )
            
            # Extract data
            await self.send_status_update(str(document_id), "processing", 30, "Extracting entities...")
            extraction_result = await self.extractor.extract(document.raw_text)
            
            # Save extraction
            await self.send_status_update(str(document_id), "processing", 70, "Saving extraction results...")
            extraction = Extraction(
                document_id=document_id,
                entities=[entity.model_dump() for entity in extraction_result.entities],
                structure=extraction_result.structure.model_dump(),
                financial_data=extraction_result.financial_data.model_dump() if extraction_result.financial_data else None,
                legal_clauses=extraction_result.legal_clauses,
                citations=extraction_result.citations,
                metadata=extraction_result.metadata,
                confidence_score=extraction_result.confidence_score
            )
            self.db.add(extraction)
            
            # Create audit log for extraction
            self.integrity.create_audit_log(
                document_id=document_id,
                operation="extract_data",
                agent="extractor",
                status="success",
                metadata={"confidence": extraction_result.confidence_score}
            )
            
            # Perform single-document synthesis
            await self.send_status_update(str(document_id), "processing", 90, "Generating report...")
            synthesis_result = await self.synthesizer.synthesize(
                [extraction_result],
                [str(document_id)]
            )
            
            # Generate report text
            report_text = self.synthesizer.generate_report_text(synthesis_result)
            
            # Save synthesis
            synthesis = DBSynthesisResult(
                document_ids=[document_id],
                executive_summary=synthesis_result.executive_summary,
                key_findings=synthesis_result.key_findings,
                analysis=synthesis_result.analysis,
                data_tables=synthesis_result.data_tables,
                recommendations=synthesis_result.recommendations,
                sources=synthesis_result.sources,
                report_text=report_text,
                report_format="text",
                confidence_score=synthesis_result.confidence_score
            )
            self.db.add(synthesis)
            
            # Create audit log for synthesis
            self.integrity.create_audit_log(
                document_id=document_id,
                operation="synthesize_report",
                agent="synthesizer",
                status="success",
                metadata={"confidence": synthesis_result.confidence_score}
            )
            
            # Update document status
            document.status = "completed"
            document.processed_at = self.db.execute("SELECT NOW()").scalar()
            self.db.commit()
            
            await self.send_status_update(str(document_id), "completed", 100, "Processing complete!")
            logger.info(f"Document processing complete: {document_id}")
            
        except Exception as e:
            logger.error(f"Error processing document {document_id}: {str(e)}")
            
            # Update document status
            document = self.db.query(Document).filter(Document.id == document_id).first()
            if document:
                document.status = "failed"
                document.error_message = str(e)
                self.db.commit()
            
            # Create audit log for failure
            self.integrity.create_audit_log(
                document_id=document_id,
                operation="process_document",
                agent="processor",
                status="failed",
                error=str(e)
            )
            
            await self.send_status_update(str(document_id), "failed", 0, f"Error: {str(e)}")

    async def process_batch(self, batch_id: UUID):
        """Process a batch of documents."""
        try:
            # Get batch
            batch = self.db.query(Batch).filter(Batch.id == batch_id).first()
            if not batch:
                logger.error(f"Batch not found: {batch_id}")
                return
            
            logger.info(f"Processing batch: {batch_id} with {batch.total} documents")
            
            # Update status
            batch.status = "processing"
            self.db.commit()
            
            # Process each document
            extractions = []
            for idx, doc_id in enumerate(batch.document_ids):
                logger.info(f"Processing document {idx+1}/{batch.total}")
                await self.process_document(doc_id)
                
                # Get extraction
                extraction_db = self.db.query(Extraction).filter(
                    Extraction.document_id == doc_id
                ).first()
                
                if extraction_db:
                    # Convert to ExtractionResult
                    from models.schemas import ExtractionResult, Entity, DocumentStructure, FinancialData
                    
                    extraction_result = ExtractionResult(
                        entities=[Entity(**e) for e in extraction_db.entities] if extraction_db.entities else [],
                        structure=DocumentStructure(**extraction_db.structure) if extraction_db.structure else DocumentStructure(),
                        financial_data=FinancialData(**extraction_db.financial_data) if extraction_db.financial_data else None,
                        legal_clauses=extraction_db.legal_clauses or [],
                        citations=extraction_db.citations or [],
                        metadata=extraction_db.metadata or {},
                        confidence_score=extraction_db.confidence_score or 0.0
                    )
                    extractions.append(extraction_result)
                
                # Update progress
                batch.progress = int((idx + 1) / batch.total * 100)
                self.db.commit()
            
            # Perform multi-document synthesis
            if extractions:
                logger.info(f"Synthesizing {len(extractions)} documents")
                synthesis_result = await self.synthesizer.synthesize(
                    extractions,
                    [str(doc_id) for doc_id in batch.document_ids]
                )
                
                # Generate report
                report_text = self.synthesizer.generate_report_text(synthesis_result)
                
                # Save synthesis
                synthesis = DBSynthesisResult(
                    document_ids=batch.document_ids,
                    executive_summary=synthesis_result.executive_summary,
                    key_findings=synthesis_result.key_findings,
                    analysis=synthesis_result.analysis,
                    data_tables=synthesis_result.data_tables,
                    recommendations=synthesis_result.recommendations,
                    sources=synthesis_result.sources,
                    report_text=report_text,
                    report_format="text",
                    confidence_score=synthesis_result.confidence_score
                )
                self.db.add(synthesis)
                self.db.commit()
                self.db.refresh(synthesis)
                
                batch.synthesis_result_id = synthesis.id
            
            # Update batch status
            batch.status = "completed"
            batch.completed_at = self.db.execute("SELECT NOW()").scalar()
            self.db.commit()
            
            logger.info(f"Batch processing complete: {batch_id}")
            
        except Exception as e:
            logger.error(f"Error processing batch {batch_id}: {str(e)}")
            
            batch = self.db.query(Batch).filter(Batch.id == batch_id).first()
            if batch:
                batch.status = "failed"
                self.db.commit()

    async def queue_document(self, document_id: UUID):
        """Queue a document for processing (async)."""
        # In production, this would add to Redis queue
        # For demo, process directly
        asyncio.create_task(self.process_document(document_id))

    async def queue_batch(self, batch_id: UUID):
        """Queue a batch for processing (async)."""
        # In production, this would add to Redis queue
        # For demo, process directly
        asyncio.create_task(self.process_batch(batch_id))
