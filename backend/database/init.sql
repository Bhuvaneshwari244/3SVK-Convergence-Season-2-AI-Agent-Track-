-- Enable pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

-- Documents table
CREATE TABLE IF NOT EXISTS documents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    source_type VARCHAR(50) NOT NULL,
    source_url TEXT,
    original_filename VARCHAR(255),
    file_hash VARCHAR(64) UNIQUE NOT NULL,
    content_type VARCHAR(100),
    raw_text TEXT,
    status VARCHAR(50) NOT NULL DEFAULT 'queued',
    error_message TEXT,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    processed_at TIMESTAMP
);

-- Create index on status for faster queries
CREATE INDEX IF NOT EXISTS idx_documents_status ON documents(status);
CREATE INDEX IF NOT EXISTS idx_documents_created_at ON documents(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_documents_file_hash ON documents(file_hash);

-- Extractions table
CREATE TABLE IF NOT EXISTS extractions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    document_id UUID NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    entities JSONB,
    structure JSONB,
    financial_data JSONB,
    legal_clauses JSONB,
    citations JSONB,
    metadata JSONB,
    confidence_score FLOAT,
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Create index on document_id for faster lookups
CREATE INDEX IF NOT EXISTS idx_extractions_document_id ON extractions(document_id);

-- Synthesis results table
CREATE TABLE IF NOT EXISTS synthesis_results (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    document_ids UUID[] NOT NULL,
    executive_summary TEXT,
    key_findings JSONB,
    analysis JSONB,
    data_tables JSONB,
    recommendations JSONB,
    sources JSONB,
    report_text TEXT,
    report_format VARCHAR(50),
    confidence_score FLOAT,
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Create GIN index for faster array searches
CREATE INDEX IF NOT EXISTS idx_synthesis_document_ids ON synthesis_results USING gin(document_ids);

-- Audit logs table
CREATE TABLE IF NOT EXISTS audit_logs (
    id BIGSERIAL PRIMARY KEY,
    document_id UUID,
    operation VARCHAR(100) NOT NULL,
    agent VARCHAR(50),
    input_hash VARCHAR(64),
    output_hash VARCHAR(64),
    status VARCHAR(50) NOT NULL,
    error TEXT,
    metadata JSONB,
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Create indexes for audit logs
CREATE INDEX IF NOT EXISTS idx_audit_logs_document_id ON audit_logs(document_id);
CREATE INDEX IF NOT EXISTS idx_audit_logs_operation ON audit_logs(operation);
CREATE INDEX IF NOT EXISTS idx_audit_logs_created_at ON audit_logs(created_at DESC);

-- Document embeddings table for semantic search
CREATE TABLE IF NOT EXISTS document_embeddings (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    document_id UUID NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    embedding vector(1536),
    chunk_text TEXT NOT NULL,
    chunk_index INT NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Create index for vector similarity search
CREATE INDEX IF NOT EXISTS idx_embeddings_document_id ON document_embeddings(document_id);
CREATE INDEX IF NOT EXISTS idx_embeddings_vector ON document_embeddings USING ivfflat (embedding vector_cosine_ops);

-- Batch processing table
CREATE TABLE IF NOT EXISTS batches (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255),
    document_ids UUID[] NOT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'queued',
    progress INT DEFAULT 0,
    total INT NOT NULL,
    synthesis_result_id UUID REFERENCES synthesis_results(id),
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    completed_at TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_batches_status ON batches(status);

-- Create a view for document statistics
CREATE OR REPLACE VIEW document_stats AS
SELECT 
    status,
    COUNT(*) as count,
    AVG(EXTRACT(EPOCH FROM (processed_at - created_at))) as avg_processing_time_seconds
FROM documents
WHERE processed_at IS NOT NULL
GROUP BY status;

-- Function to update document status
CREATE OR REPLACE FUNCTION update_document_status(
    doc_id UUID,
    new_status VARCHAR(50),
    error_msg TEXT DEFAULT NULL
) RETURNS VOID AS $$
BEGIN
    UPDATE documents
    SET status = new_status,
        error_message = error_msg,
        processed_at = CASE WHEN new_status IN ('completed', 'failed') THEN NOW() ELSE processed_at END
    WHERE id = doc_id;
END;
$$ LANGUAGE plpgsql;
