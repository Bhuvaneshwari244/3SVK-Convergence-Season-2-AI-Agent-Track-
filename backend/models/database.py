from sqlalchemy import create_engine, Column, String, Text, TIMESTAMP, Float, ARRAY, Integer, BigInteger
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.dialects.postgresql import UUID, JSONB
from datetime import datetime
import uuid

from config.settings import settings

# Create database engine
engine = create_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class Document(Base):
    __tablename__ = "documents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    source_type = Column(String(50), nullable=False)
    source_url = Column(Text)
    original_filename = Column(String(255))
    file_hash = Column(String(64), unique=True, nullable=False)
    content_type = Column(String(100))
    raw_text = Column(Text)
    status = Column(String(50), nullable=False, default='queued')
    error_message = Column(Text)
    created_at = Column(TIMESTAMP, nullable=False, default=datetime.utcnow)
    processed_at = Column(TIMESTAMP)


class Extraction(Base):
    __tablename__ = "extractions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    document_id = Column(UUID(as_uuid=True), nullable=False)
    entities = Column(JSONB)
    structure = Column(JSONB)
    financial_data = Column(JSONB)
    legal_clauses = Column(JSONB)
    citations = Column(JSONB)
    metadata = Column(JSONB)
    confidence_score = Column(Float)
    created_at = Column(TIMESTAMP, nullable=False, default=datetime.utcnow)


class SynthesisResult(Base):
    __tablename__ = "synthesis_results"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    document_ids = Column(ARRAY(UUID(as_uuid=True)), nullable=False)
    executive_summary = Column(Text)
    key_findings = Column(JSONB)
    analysis = Column(JSONB)
    data_tables = Column(JSONB)
    recommendations = Column(JSONB)
    sources = Column(JSONB)
    report_text = Column(Text)
    report_format = Column(String(50))
    confidence_score = Column(Float)
    created_at = Column(TIMESTAMP, nullable=False, default=datetime.utcnow)


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    document_id = Column(UUID(as_uuid=True))
    operation = Column(String(100), nullable=False)
    agent = Column(String(50))
    input_hash = Column(String(64))
    output_hash = Column(String(64))
    status = Column(String(50), nullable=False)
    error = Column(Text)
    metadata = Column(JSONB)
    created_at = Column(TIMESTAMP, nullable=False, default=datetime.utcnow)


class Batch(Base):
    __tablename__ = "batches"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255))
    document_ids = Column(ARRAY(UUID(as_uuid=True)), nullable=False)
    status = Column(String(50), nullable=False, default='queued')
    progress = Column(Integer, default=0)
    total = Column(Integer, nullable=False)
    synthesis_result_id = Column(UUID(as_uuid=True))
    created_at = Column(TIMESTAMP, nullable=False, default=datetime.utcnow)
    completed_at = Column(TIMESTAMP)


# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
