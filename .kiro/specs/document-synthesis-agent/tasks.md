# Tasks: Intelligent Document Synthesis & Analysis Agent

## Phase 1: Project Setup & Infrastructure

### Task 1.1: Initialize Project Structure
**Status**: todo  
**Priority**: high  
**Estimate**: 30 minutes

Create the basic project structure with all necessary directories and configuration files.

**Acceptance Criteria**:
- [ ] Python project with Poetry/pip requirements
- [ ] Docker and Docker Compose configuration
- [ ] Frontend React project initialized
- [ ] Git repository with .gitignore
- [ ] README with setup instructions
- [ ] Environment variable templates

**Files**:
```
project-root/
├── backend/
│   ├── api/
│   ├── agents/
│   ├── services/
│   ├── models/
│   ├── config/
│   └── tests/
├── frontend/
│   ├── src/
│   ├── public/
│   └── package.json
├── docker-compose.yml
├── .env.example
└── README.md
```

---

### Task 1.2: Setup PostgreSQL with pgvector
**Status**: todo  
**Priority**: high  
**Estimate**: 20 minutes

Configure PostgreSQL database with pgvector extension for vector embeddings.

**Acceptance Criteria**:
- [ ] PostgreSQL 15+ running in Docker
- [ ] pgvector extension installed
- [ ] Database schema created (documents, extractions, synthesis_results, audit_logs, document_embeddings)
- [ ] Database migration scripts
- [ ] Connection pooling configured

---

### Task 1.3: Setup Redis for Queuing
**Status**: todo  
**Priority**: high  
**Estimate**: 15 minutes

Configure Redis for task queuing and caching.

**Acceptance Criteria**:
- [ ] Redis 7+ running in Docker
- [ ] Redis connection configured in backend
- [ ] Queue manager implemented
- [ ] Caching layer implemented

---

### Task 1.4: Setup FastAPI Backend
**Status**: todo  
**Priority**: high  
**Estimate**: 45 minutes

Initialize FastAPI application with basic configuration and middleware.

**Acceptance Criteria**:
- [ ] FastAPI app initialized
- [ ] CORS middleware configured
- [ ] Rate limiting middleware
- [ ] Error handling middleware
- [ ] OpenAPI documentation enabled
- [ ] Health check endpoint
- [ ] Database connection management

---

## Phase 2: Document Ingestion

### Task 2.1: Implement File Upload Endpoint
**Status**: todo  
**Priority**: high  
**Estimate**: 1 hour

Create API endpoint for document file uploads with validation.

**Acceptance Criteria**:
- [ ] POST /api/v1/documents/upload endpoint
- [ ] Support PDF, DOCX, TXT, HTML formats
- [ ] File size validation (max 50MB)
- [ ] File type validation
- [ ] Store uploaded files
- [ ] Return document ID and status

---

### Task 2.2: Implement Text Extraction Service
**Status**: todo  
**Priority**: high  
**Estimate**: 2 hours

Build service to extract text from various document formats.

**Acceptance Criteria**:
- [ ] PDF text extraction (PyPDF2, pdfplumber)
- [ ] DOCX text extraction (python-docx)
- [ ] HTML text extraction (BeautifulSoup)
- [ ] TXT file reading
- [ ] Handle multi-page documents
- [ ] Preserve document structure
- [ ] Error handling for corrupted files

---

### Task 2.3: Implement Document Hash & Validation
**Status**: todo  
**Priority**: medium  
**Estimate**: 45 minutes

Add document integrity validation and checksum generation.

**Acceptance Criteria**:
- [ ] Calculate SHA-256 hash for uploaded files
- [ ] Detect duplicate documents
- [ ] Validate document format
- [ ] Store hash in database
- [ ] Implement deduplication logic

---

### Task 2.4: Implement arXiv API Integration
**Status**: todo  
**Priority**: medium  
**Estimate**: 1.5 hours

Integrate with arXiv API to fetch research papers.

**Acceptance Criteria**:
- [ ] POST /api/v1/sources/arxiv endpoint
- [ ] Search arXiv by query
- [ ] Download PDF from arXiv
- [ ] Extract metadata (title, authors, date)
- [ ] Store in documents table
- [ ] Handle API rate limits

---

### Task 2.5: Implement SEC EDGAR API Integration
**Status**: todo  
**Priority**: medium  
**Estimate**: 2 hours

Integrate with SEC EDGAR API to fetch financial filings.

**Acceptance Criteria**:
- [ ] POST /api/v1/sources/sec endpoint
- [ ] Search by ticker symbol
- [ ] Fetch 10-K, 10-Q, 8-K filings
- [ ] Parse HTML filings
- [ ] Extract financial tables
- [ ] Store in documents table

---

### Task 2.6: Implement Batch Upload
**Status**: todo  
**Priority**: low  
**Estimate**: 1 hour

Support uploading multiple documents at once.

**Acceptance Criteria**:
- [ ] POST /api/v1/documents/batch endpoint
- [ ] Accept multiple files (up to 20)
- [ ] Process files in parallel
- [ ] Return batch ID and individual document IDs
- [ ] Track batch processing status

---

## Phase 3: LangGraph Agent Orchestrator

### Task 3.1: Setup LangGraph & LLM Configuration
**Status**: todo  
**Priority**: high  
**Estimate**: 1 hour

Configure LangGraph and LLM provider (OpenAI/Anthropic).

**Acceptance Criteria**:
- [ ] Install LangGraph and LangChain
- [ ] Configure OpenAI or Anthropic API keys
- [ ] Create LLM client wrapper
- [ ] Implement token counting
- [ ] Add cost tracking
- [ ] Error handling for API failures

---

### Task 3.2: Define Agent State Schema
**Status**: todo  
**Priority**: high  
**Estimate**: 30 minutes

Create TypedDict for agent state management.

**Acceptance Criteria**:
- [ ] AgentState TypedDict defined
- [ ] Include document_id, raw_text, extracted_data, synthesis_result, report, errors, metadata
- [ ] Serialization/deserialization methods
- [ ] State validation

---

### Task 3.3: Implement LangGraph Workflow
**Status**: todo  
**Priority**: high  
**Estimate**: 2 hours

Build the main orchestrator workflow using LangGraph.

**Acceptance Criteria**:
- [ ] Define workflow graph (Validate → Extract → Synthesize → Report)
- [ ] Implement state transitions
- [ ] Add conditional edges for error handling
- [ ] Implement parallel processing support
- [ ] Add logging for each step
- [ ] Emit progress events

---

### Task 3.4: Implement Task Queue Integration
**Status**: todo  
**Priority**: high  
**Estimate**: 1.5 hours

Integrate orchestrator with Redis task queue.

**Acceptance Criteria**:
- [ ] Worker process to consume queue
- [ ] Enqueue documents for processing
- [ ] Handle concurrent workers
- [ ] Implement retry logic (3 attempts)
- [ ] Dead letter queue for failures
- [ ] Update document status in DB

---

## Phase 4: Extractor Agent

### Task 4.1: Implement Named Entity Extraction
**Status**: todo  
**Priority**: high  
**Estimate**: 2 hours

Extract named entities using LLM.

**Acceptance Criteria**:
- [ ] Extract PERSON, ORGANIZATION, LOCATION, DATE entities
- [ ] Extract MONEY, PERCENTAGE, QUANTITY
- [ ] Extract LAW, CASE, STATUTE (for legal docs)
- [ ] Return confidence scores
- [ ] Handle long documents (chunking)
- [ ] Store in extractions table

---

### Task 4.2: Implement Document Structure Parsing
**Status**: todo  
**Priority**: medium  
**Estimate**: 2 hours

Parse document structure (headers, sections, tables, lists).

**Acceptance Criteria**:
- [ ] Identify headers and sections
- [ ] Extract tables with structure
- [ ] Extract bullet lists and numbered lists
- [ ] Maintain hierarchical structure
- [ ] Preserve formatting metadata
- [ ] Return structured JSON

---

### Task 4.3: Implement Financial Data Extraction
**Status**: todo  
**Priority**: medium  
**Estimate**: 1.5 hours

Extract financial figures and metrics.

**Acceptance Criteria**:
- [ ] Identify revenue, profit, expenses
- [ ] Extract currency and units
- [ ] Parse financial tables
- [ ] Calculate year-over-year changes
- [ ] Validate numerical accuracy
- [ ] Link to source sections

---

### Task 4.4: Implement Legal Clause Extraction
**Status**: todo  
**Priority**: low  
**Estimate**: 1.5 hours

Extract legal clauses and terms from contracts.

**Acceptance Criteria**:
- [ ] Identify contract clauses
- [ ] Extract terms and conditions
- [ ] Identify parties involved
- [ ] Extract dates and deadlines
- [ ] Classify clause types
- [ ] Link to source paragraphs

---

### Task 4.5: Implement Citation Extraction
**Status**: todo  
**Priority**: low  
**Estimate**: 1 hour

Extract citations and references.

**Acceptance Criteria**:
- [ ] Identify academic citations
- [ ] Extract DOIs and URLs
- [ ] Parse legal citations (case law)
- [ ] Link citations to context
- [ ] Validate citation formats

---

### Task 4.6: Implement Extraction Validation
**Status**: todo  
**Priority**: medium  
**Estimate**: 1 hour

Validate extracted data against source document.

**Acceptance Criteria**:
- [ ] Cross-check entities with source text
- [ ] Calculate confidence scores
- [ ] Flag low-confidence extractions
- [ ] Implement validation rules
- [ ] Generate validation report

---

## Phase 5: Synthesis Agent

### Task 5.1: Implement Multi-Document Analysis
**Status**: todo  
**Priority**: high  
**Estimate**: 2 hours

Analyze extracted data across multiple documents.

**Acceptance Criteria**:
- [ ] Aggregate extractions from multiple docs
- [ ] Identify common entities
- [ ] Compare financial metrics across docs
- [ ] Detect contradictions
- [ ] Calculate aggregate statistics

---

### Task 5.2: Implement Pattern Detection
**Status**: todo  
**Priority**: medium  
**Estimate**: 1.5 hours

Identify patterns and trends in data.

**Acceptance Criteria**:
- [ ] Time-series trend analysis
- [ ] Frequency analysis for entities
- [ ] Correlation detection
- [ ] Anomaly detection
- [ ] Return structured patterns

---

### Task 5.3: Implement Cross-Referencing
**Status**: todo  
**Priority**: medium  
**Estimate**: 1.5 hours

Cross-reference information across documents.

**Acceptance Criteria**:
- [ ] Link related entities across docs
- [ ] Match similar sections
- [ ] Identify corroborating evidence
- [ ] Flag conflicting information
- [ ] Build entity relationship graph

---

### Task 5.4: Implement Report Generation
**Status**: todo  
**Priority**: high  
**Estimate**: 2.5 hours

Generate structured business reports.

**Acceptance Criteria**:
- [ ] Executive summary generation
- [ ] Key findings section
- [ ] Analysis section with trends/patterns
- [ ] Data tables with statistics
- [ ] Recommendations section
- [ ] Source citations with links
- [ ] Support multiple report formats (JSON, Markdown, HTML)

---

### Task 5.5: Implement Report Templates
**Status**: todo  
**Priority**: low  
**Estimate**: 1 hour

Create customizable report templates for different document types.

**Acceptance Criteria**:
- [ ] Financial report template (10-K analysis)
- [ ] Legal document template (contract review)
- [ ] Technical report template (research papers)
- [ ] Generic multi-document template
- [ ] Template customization API

---

## Phase 6: Data Integrity & Audit

### Task 6.1: Implement Data Lineage Tracking
**Status**: todo  
**Priority**: high  
**Estimate**: 1.5 hours

Track data transformations from source to report.

**Acceptance Criteria**:
- [ ] Log each transformation step
- [ ] Link output to input data
- [ ] Store input/output hashes
- [ ] Implement lineage query API
- [ ] Visualize data flow

---

### Task 6.2: Implement Audit Logging
**Status**: todo  
**Priority**: high  
**Estimate**: 1 hour

Create comprehensive audit logs for all operations.

**Acceptance Criteria**:
- [ ] Log all document operations
- [ ] Log all agent actions
- [ ] Include timestamps and agent IDs
- [ ] Store success/failure status
- [ ] Include error details
- [ ] Implement audit log queries

---

### Task 6.3: Implement Validation Service
**Status**: todo  
**Priority**: medium  
**Estimate**: 1 hour

Validate extracted data against source documents.

**Acceptance Criteria**:
- [ ] Text-based validation (exact match)
- [ ] Semantic similarity validation
- [ ] Numerical accuracy validation
- [ ] Return validation score
- [ ] Flag validation failures

---

### Task 6.4: Implement Consistency Checks
**Status**: todo  
**Priority**: low  
**Estimate**: 45 minutes

Check for inconsistencies in processed data.

**Acceptance Criteria**:
- [ ] Check entity consistency across docs
- [ ] Validate date ranges
- [ ] Check numerical consistency
- [ ] Flag contradictions
- [ ] Generate consistency report

---

## Phase 7: API Endpoints

### Task 7.1: Implement Document Status Endpoint
**Status**: todo  
**Priority**: high  
**Estimate**: 30 minutes

Get processing status for a document.

**Acceptance Criteria**:
- [ ] GET /api/v1/documents/{id} endpoint
- [ ] Return status (queued, processing, completed, failed)
- [ ] Return progress percentage
- [ ] Return error details if failed
- [ ] Include estimated completion time

---

### Task 7.2: Implement Extraction Results Endpoint
**Status**: todo  
**Priority**: high  
**Estimate**: 30 minutes

Retrieve extraction results for a document.

**Acceptance Criteria**:
- [ ] GET /api/v1/documents/{id}/extract endpoint
- [ ] Return full extraction data
- [ ] Include confidence scores
- [ ] Support pagination for large results
- [ ] Support filtering by entity type

---

### Task 7.3: Implement Report Endpoint
**Status**: todo  
**Priority**: high  
**Estimate**: 45 minutes

Retrieve synthesis report for document(s).

**Acceptance Criteria**:
- [ ] GET /api/v1/documents/{id}/report endpoint
- [ ] Support multiple document IDs
- [ ] Return report in requested format (JSON, HTML, PDF)
- [ ] Include download headers
- [ ] Support custom templates

---

### Task 7.4: Implement Search Endpoint
**Status**: todo  
**Priority**: medium  
**Estimate**: 1.5 hours

Search processed documents by content or metadata.

**Acceptance Criteria**:
- [ ] GET /api/v1/documents/search endpoint
- [ ] Full-text search in documents
- [ ] Semantic search using embeddings
- [ ] Filter by document type, date, status
- [ ] Sort by relevance or date
- [ ] Pagination support

---

### Task 7.5: Implement WebSocket for Real-Time Updates
**Status**: todo  
**Priority**: medium  
**Estimate**: 1.5 hours

Provide real-time processing status via WebSocket.

**Acceptance Criteria**:
- [ ] WS /ws/documents/{id} endpoint
- [ ] Emit status updates
- [ ] Emit progress percentage
- [ ] Emit completion event
- [ ] Emit error events
- [ ] Support reconnection

---

### Task 7.6: Implement Batch Processing Endpoint
**Status**: todo  
**Priority**: low  
**Estimate**: 1 hour

Create and track batch processing jobs.

**Acceptance Criteria**:
- [ ] POST /api/v1/batches endpoint
- [ ] GET /api/v1/batches/{id} status
- [ ] Support up to 100 documents per batch
- [ ] Return batch-level report
- [ ] Track individual document status

---

## Phase 8: Frontend Dashboard

### Task 8.1: Setup React Project with TypeScript
**Status**: todo  
**Priority**: high  
**Estimate**: 30 minutes

Initialize React frontend with TypeScript and Vite.

**Acceptance Criteria**:
- [ ] React 18 + TypeScript project
- [ ] Vite build configuration
- [ ] Tailwind CSS setup
- [ ] shadcn/ui components installed
- [ ] React Router configured
- [ ] API client setup (axios/fetch)

---

### Task 8.2: Implement Upload Page
**Status**: todo  
**Priority**: high  
**Estimate**: 2 hours

Build document upload interface.

**Acceptance Criteria**:
- [ ] Drag-and-drop file upload
- [ ] File picker button
- [ ] URL input for external documents
- [ ] Multi-file upload support
- [ ] Upload progress indicators
- [ ] File validation and error messages
- [ ] Navigate to status page after upload

---

### Task 8.3: Implement Document List Page
**Status**: todo  
**Priority**: high  
**Estimate**: 1.5 hours

Display list of uploaded documents with status.

**Acceptance Criteria**:
- [ ] Table view with document name, type, status, date
- [ ] Status badges (queued, processing, completed, failed)
- [ ] Click to view details
- [ ] Filtering by status and date
- [ ] Search by document name
- [ ] Pagination

---

### Task 8.4: Implement Document Details Page
**Status**: todo  
**Priority**: high  
**Estimate**: 2 hours

Show detailed information for a single document.

**Acceptance Criteria**:
- [ ] Document metadata display
- [ ] Processing status with progress bar
- [ ] Real-time updates via WebSocket
- [ ] View extraction results
- [ ] View synthesis report
- [ ] Download report button
- [ ] View audit log

---

### Task 8.5: Implement Extraction Results Viewer
**Status**: todo  
**Priority**: medium  
**Estimate**: 2 hours

Display extracted entities and structure.

**Acceptance Criteria**:
- [ ] Entity list with types and confidence scores
- [ ] Highlight entities in source text
- [ ] Document structure tree view
- [ ] Tables display
- [ ] Financial data visualization
- [ ] Filter by entity type

---

### Task 8.6: Implement Report Viewer
**Status**: todo  
**Priority**: high  
**Estimate**: 2 hours

Display synthesis reports with formatting.

**Acceptance Criteria**:
- [ ] Executive summary display
- [ ] Key findings section
- [ ] Analysis section with charts
- [ ] Data tables
- [ ] Recommendations display
- [ ] Source citations with links
- [ ] Export buttons (PDF, DOCX, JSON)

---

### Task 8.7: Implement Search Interface
**Status**: todo  
**Priority**: medium  
**Estimate**: 1.5 hours

Build search page for finding documents.

**Acceptance Criteria**:
- [ ] Search input with auto-suggest
- [ ] Search results list
- [ ] Highlight matching text
- [ ] Filter by document type
- [ ] Sort by relevance or date
- [ ] Pagination

---

### Task 8.8: Implement Integrations Page
**Status**: todo  
**Priority**: low  
**Estimate**: 1.5 hours

Configure external API integrations (arXiv, SEC).

**Acceptance Criteria**:
- [ ] arXiv search form
- [ ] SEC ticker lookup form
- [ ] Show fetched documents
- [ ] Add to processing queue
- [ ] Save integration settings

---

### Task 8.9: Implement Metrics Dashboard
**Status**: todo  
**Priority**: low  
**Estimate**: 2 hours

Display system metrics and analytics.

**Acceptance Criteria**:
- [ ] Documents processed count
- [ ] Average processing time
- [ ] Success/failure rates
- [ ] Charts for trends over time
- [ ] Entity frequency charts
- [ ] Cost tracking (LLM tokens)

---

## Phase 9: Testing & Quality Assurance

### Task 9.1: Write Unit Tests for Backend
**Status**: todo  
**Priority**: high  
**Estimate**: 3 hours

Test individual backend components.

**Acceptance Criteria**:
- [ ] Test text extraction functions
- [ ] Test entity extraction
- [ ] Test document validation
- [ ] Test API endpoints
- [ ] Test database operations
- [ ] 80%+ code coverage

---

### Task 9.2: Write Integration Tests
**Status**: todo  
**Priority**: high  
**Estimate**: 2 hours

Test complete workflows end-to-end.

**Acceptance Criteria**:
- [ ] Test document upload → extraction → synthesis flow
- [ ] Test multi-document synthesis
- [ ] Test API integration flows
- [ ] Test error handling and recovery
- [ ] Test WebSocket connections

---

### Task 9.3: Write Frontend Tests
**Status**: todo  
**Priority**: medium  
**Estimate**: 2 hours

Test React components and user interactions.

**Acceptance Criteria**:
- [ ] Test upload component
- [ ] Test document list
- [ ] Test report viewer
- [ ] Test search functionality
- [ ] Test error states
- [ ] Use React Testing Library

---

### Task 9.4: Perform Load Testing
**Status**: todo  
**Priority**: medium  
**Estimate**: 1.5 hours

Test system under concurrent load.

**Acceptance Criteria**:
- [ ] Test 50+ concurrent uploads
- [ ] Measure average processing time
- [ ] Measure API response times
- [ ] Test queue performance
- [ ] Identify bottlenecks
- [ ] Use Locust or k6

---

### Task 9.5: Validate Extraction Accuracy
**Status**: todo  
**Priority**: high  
**Estimate**: 2 hours

Test extraction accuracy with ground truth data.

**Acceptance Criteria**:
- [ ] Create test dataset with labeled entities
- [ ] Run extraction on test set
- [ ] Calculate precision, recall, F1 score
- [ ] Validate against 95% accuracy requirement
- [ ] Test on multiple document types

---

## Phase 10: Documentation & Deployment

### Task 10.1: Write API Documentation
**Status**: todo  
**Priority**: medium  
**Estimate**: 1 hour

Document all API endpoints.

**Acceptance Criteria**:
- [ ] OpenAPI/Swagger documentation
- [ ] Example requests and responses
- [ ] Authentication guide
- [ ] Error code reference
- [ ] Rate limiting documentation

---

### Task 10.2: Write User Guide
**Status**: todo  
**Priority**: medium  
**Estimate**: 1.5 hours

Create user documentation.

**Acceptance Criteria**:
- [ ] Getting started guide
- [ ] Upload documents tutorial
- [ ] Using integrations guide
- [ ] Reading reports guide
- [ ] Troubleshooting section
- [ ] FAQ

---

### Task 10.3: Write Developer Guide
**Status**: todo  
**Priority**: low  
**Estimate**: 1 hour

Document system architecture and setup.

**Acceptance Criteria**:
- [ ] Architecture overview
- [ ] Setup instructions
- [ ] Configuration guide
- [ ] Adding new integrations guide
- [ ] Testing guide
- [ ] Deployment guide

---

### Task 10.4: Create Demo Dataset
**Status**: todo  
**Priority**: high  
**Estimate**: 1 hour

Prepare real documents for competition demo.

**Acceptance Criteria**:
- [ ] 10+ research papers from arXiv
- [ ] 5+ SEC filings
- [ ] 3+ legal documents
- [ ] Cover diverse topics
- [ ] Demonstrate multi-document synthesis
- [ ] Prepare demo script

---

### Task 10.5: Setup Docker Deployment
**Status**: todo  
**Priority**: high  
**Estimate**: 1.5 hours

Configure Docker containers for deployment.

**Acceptance Criteria**:
- [ ] Dockerfile for backend
- [ ] Dockerfile for frontend
- [ ] Docker Compose with all services
- [ ] Environment variable configuration
- [ ] Volume mounts for persistence
- [ ] Nginx reverse proxy
- [ ] Health checks

---

### Task 10.6: Create Demo Video
**Status**: todo  
**Priority**: medium  
**Estimate**: 2 hours

Record demonstration video for judges.

**Acceptance Criteria**:
- [ ] Show document upload
- [ ] Show real-time processing
- [ ] Show extraction results
- [ ] Show multi-document synthesis
- [ ] Show data integrity features
- [ ] Highlight scalability metrics
- [ ] 5-10 minutes duration

---

### Task 10.7: Prepare Presentation
**Status**: todo  
**Priority**: high  
**Estimate**: 2 hours

Create presentation for competition judges.

**Acceptance Criteria**:
- [ ] System architecture slides
- [ ] Feature demonstrations
- [ ] Scalability metrics
- [ ] Data integrity approach
- [ ] Real-world use cases
- [ ] Future enhancements
- [ ] 15-20 slides

---

## Summary

**Total Tasks**: 72  
**Estimated Time**: ~75 hours  
**Priority Breakdown**:
- High: 35 tasks (~40 hours)
- Medium: 24 tasks (~25 hours)
- Low: 13 tasks (~10 hours)

**Phase Breakdown**:
1. Project Setup: 4 tasks, ~2 hours
2. Document Ingestion: 6 tasks, ~8 hours
3. Agent Orchestrator: 4 tasks, ~5 hours
4. Extractor Agent: 6 tasks, ~10 hours
5. Synthesis Agent: 5 tasks, ~9 hours
6. Data Integrity: 4 tasks, ~5 hours
7. API Endpoints: 6 tasks, ~6 hours
8. Frontend: 9 tasks, ~14 hours
9. Testing: 5 tasks, ~11 hours
10. Documentation: 7 tasks, ~10 hours

**Critical Path** (minimum viable for demo):
Phase 1 → Phase 2 (Tasks 2.1-2.2) → Phase 3 → Phase 4 (Task 4.1) → Phase 5 (Tasks 5.1, 5.4) → Phase 6 (Tasks 6.1-6.2) → Phase 7 (Tasks 7.1-7.3) → Phase 8 (Tasks 8.1-8.4, 8.6) → Phase 10 (Tasks 10.4-10.7)

**Estimated MVP Time**: ~35-40 hours
