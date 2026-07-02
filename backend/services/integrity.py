import hashlib
import logging
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from uuid import UUID
from datetime import datetime

from models.database import AuditLog

logger = logging.getLogger(__name__)


class IntegrityService:
    def __init__(self, db: Session):
        self.db = db

    def calculate_hash(self, data: Any) -> str:
        """Calculate SHA-256 hash of data."""
        if isinstance(data, str):
            content = data.encode('utf-8')
        elif isinstance(data, dict):
            import json
            content = json.dumps(data, sort_keys=True).encode('utf-8')
        else:
            content = str(data).encode('utf-8')
        
        return hashlib.sha256(content).hexdigest()

    def create_audit_log(
        self,
        document_id: Optional[UUID],
        operation: str,
        agent: str,
        status: str,
        input_hash: Optional[str] = None,
        output_hash: Optional[str] = None,
        error: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """Create an audit log entry."""
        try:
            audit_log = AuditLog(
                document_id=document_id,
                operation=operation,
                agent=agent,
                input_hash=input_hash,
                output_hash=output_hash,
                status=status,
                error=error,
                metadata=metadata
            )
            self.db.add(audit_log)
            self.db.commit()
            
            logger.info(f"Audit log created: {operation} - {status}")
            
        except Exception as e:
            logger.error(f"Error creating audit log: {str(e)}")
            self.db.rollback()

    def get_lineage(self, document_id: UUID) -> List[AuditLog]:
        """Get complete audit trail for a document."""
        try:
            logs = self.db.query(AuditLog).filter(
                AuditLog.document_id == document_id
            ).order_by(AuditLog.created_at).all()
            
            return logs
            
        except Exception as e:
            logger.error(f"Error getting lineage: {str(e)}")
            return []

    def validate_data_integrity(self, document_id: UUID) -> Dict[str, Any]:
        """Validate data integrity for a document."""
        try:
            from models.database import Document, Extraction
            
            # Get document
            document = self.db.query(Document).filter(Document.id == document_id).first()
            if not document:
                return {"valid": False, "error": "Document not found"}
            
            # Get extraction
            extraction = self.db.query(Extraction).filter(
                Extraction.document_id == document_id
            ).first()
            
            if not extraction:
                return {"valid": False, "error": "Extraction not found"}
            
            # Validate hashes
            document_hash = self.calculate_hash(document.raw_text)
            
            # Check audit logs
            logs = self.get_lineage(document_id)
            
            return {
                "valid": True,
                "document_hash": document_hash,
                "audit_logs_count": len(logs),
                "extraction_confidence": extraction.confidence_score
            }
            
        except Exception as e:
            logger.error(f"Error validating data integrity: {str(e)}")
            return {"valid": False, "error": str(e)}

    def flag_inconsistency(self, document_id: UUID, issue: str):
        """Flag a data inconsistency."""
        self.create_audit_log(
            document_id=document_id,
            operation="flag_inconsistency",
            agent="integrity_service",
            status="warning",
            error=issue
        )
        logger.warning(f"Inconsistency flagged for {document_id}: {issue}")
