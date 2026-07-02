import hashlib
import os
from typing import List
from fastapi import UploadFile, HTTPException
from sqlalchemy.orm import Session
import PyPDF2
import pdfplumber
from docx import Document as DocxDocument
from bs4 import BeautifulSoup
import arxiv
import requests
import logging

from models.database import Document
from models.schemas import SourceType
from config.settings import settings

logger = logging.getLogger(__name__)


class IngestionService:
    def __init__(self, db: Session):
        self.db = db
        self.upload_dir = settings.UPLOAD_DIR
        os.makedirs(self.upload_dir, exist_ok=True)

    def calculate_hash(self, content: bytes) -> str:
        """Calculate SHA-256 hash of content."""
        return hashlib.sha256(content).hexdigest()

    def extract_text_from_pdf(self, file_path: str) -> str:
        """Extract text from PDF file."""
        try:
            # Try pdfplumber first (better for tables)
            with pdfplumber.open(file_path) as pdf:
                text = ""
                for page in pdf.pages:
                    text += page.extract_text() or ""
            
            if text.strip():
                return text
            
            # Fallback to PyPDF2
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text() or ""
            
            return text
        except Exception as e:
            logger.error(f"Error extracting PDF text: {str(e)}")
            raise

    def extract_text_from_docx(self, file_path: str) -> str:
        """Extract text from DOCX file."""
        try:
            doc = DocxDocument(file_path)
            text = "\n".join([para.text for para in doc.paragraphs])
            return text
        except Exception as e:
            logger.error(f"Error extracting DOCX text: {str(e)}")
            raise

    def extract_text_from_html(self, file_path: str) -> str:
        """Extract text from HTML file."""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                soup = BeautifulSoup(file.read(), 'html.parser')
                # Remove script and style elements
                for script in soup(["script", "style"]):
                    script.decompose()
                text = soup.get_text()
                # Clean up whitespace
                lines = (line.strip() for line in text.splitlines())
                text = '\n'.join(line for line in lines if line)
            return text
        except Exception as e:
            logger.error(f"Error extracting HTML text: {str(e)}")
            raise

    def extract_text(self, file_path: str, content_type: str) -> str:
        """Extract text based on file type."""
        if content_type == "application/pdf" or file_path.endswith('.pdf'):
            return self.extract_text_from_pdf(file_path)
        elif content_type in ["application/vnd.openxmlformats-officedocument.wordprocessingml.document", "application/msword"] or file_path.endswith('.docx'):
            return self.extract_text_from_docx(file_path)
        elif content_type == "text/html" or file_path.endswith('.html'):
            return self.extract_text_from_html(file_path)
        elif content_type == "text/plain" or file_path.endswith('.txt'):
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        else:
            raise ValueError(f"Unsupported file type: {content_type}")

    async def ingest_file(self, file: UploadFile) -> Document:
        """Ingest uploaded file."""
        try:
            # Validate file size
            content = await file.read()
            file_size_mb = len(content) / (1024 * 1024)
            if file_size_mb > settings.MAX_FILE_SIZE_MB:
                raise HTTPException(
                    status_code=400,
                    detail=f"File size exceeds maximum of {settings.MAX_FILE_SIZE_MB}MB"
                )
            
            # Calculate hash and check for duplicates
            file_hash = self.calculate_hash(content)
            existing_doc = self.db.query(Document).filter(
                Document.file_hash == file_hash
            ).first()
            
            if existing_doc:
                logger.info(f"Duplicate document found: {file_hash}")
                return existing_doc
            
            # Save file
            file_path = os.path.join(self.upload_dir, f"{file_hash}_{file.filename}")
            with open(file_path, 'wb') as f:
                f.write(content)
            
            # Extract text
            text = self.extract_text(file_path, file.content_type)
            
            # Create database record
            document = Document(
                source_type=SourceType.UPLOAD.value,
                original_filename=file.filename,
                file_hash=file_hash,
                content_type=file.content_type,
                raw_text=text,
                status="queued"
            )
            
            self.db.add(document)
            self.db.commit()
            self.db.refresh(document)
            
            logger.info(f"Document ingested: {document.id}")
            return document
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error ingesting file: {str(e)}")
            self.db.rollback()
            raise HTTPException(status_code=500, detail=str(e))

    async def ingest_from_arxiv(self, query: str, max_results: int = 10) -> List[Document]:
        """Fetch and ingest papers from arXiv."""
        try:
            search = arxiv.Search(
                query=query,
                max_results=max_results,
                sort_by=arxiv.SortCriterion.SubmittedDate
            )
            
            documents = []
            for result in search.results():
                # Download PDF
                pdf_url = result.pdf_url
                response = requests.get(pdf_url)
                
                if response.status_code != 200:
                    logger.warning(f"Failed to download: {pdf_url}")
                    continue
                
                content = response.content
                file_hash = self.calculate_hash(content)
                
                # Check for duplicates
                existing_doc = self.db.query(Document).filter(
                    Document.file_hash == file_hash
                ).first()
                
                if existing_doc:
                    documents.append(existing_doc)
                    continue
                
                # Save PDF
                filename = f"{result.get_short_id()}.pdf"
                file_path = os.path.join(self.upload_dir, f"{file_hash}_{filename}")
                with open(file_path, 'wb') as f:
                    f.write(content)
                
                # Extract text
                text = self.extract_text_from_pdf(file_path)
                
                # Create database record
                document = Document(
                    source_type=SourceType.ARXIV.value,
                    source_url=pdf_url,
                    original_filename=filename,
                    file_hash=file_hash,
                    content_type="application/pdf",
                    raw_text=text,
                    status="queued"
                )
                
                self.db.add(document)
                self.db.commit()
                self.db.refresh(document)
                
                documents.append(document)
                logger.info(f"arXiv paper ingested: {document.id}")
            
            return documents
            
        except Exception as e:
            logger.error(f"Error ingesting from arXiv: {str(e)}")
            self.db.rollback()
            raise HTTPException(status_code=500, detail=str(e))

    async def ingest_from_sec(self, ticker: str, form_type: str = "10-K") -> Document:
        """Fetch and ingest SEC filing."""
        try:
            # Note: This is a simplified implementation
            # In production, use SEC EDGAR API properly
            
            headers = {"User-Agent": settings.SEC_EDGAR_USER_AGENT}
            
            # Get company CIK (simplified - should lookup from ticker)
            # For demo, we'll use a placeholder URL
            url = f"https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={ticker}&type={form_type}&dateb=&owner=exclude&count=1"
            
            response = requests.get(url, headers=headers)
            if response.status_code != 200:
                raise HTTPException(status_code=404, detail=f"SEC filing not found for {ticker}")
            
            # Parse HTML to get filing URL (simplified)
            soup = BeautifulSoup(response.text, 'html.parser')
            text = soup.get_text()
            
            # Calculate hash
            content = response.content
            file_hash = self.calculate_hash(content)
            
            # Check for duplicates
            existing_doc = self.db.query(Document).filter(
                Document.file_hash == file_hash
            ).first()
            
            if existing_doc:
                return existing_doc
            
            # Create database record
            document = Document(
                source_type=SourceType.SEC_EDGAR.value,
                source_url=url,
                original_filename=f"{ticker}_{form_type}.html",
                file_hash=file_hash,
                content_type="text/html",
                raw_text=text,
                status="queued"
            )
            
            self.db.add(document)
            self.db.commit()
            self.db.refresh(document)
            
            logger.info(f"SEC filing ingested: {document.id}")
            return document
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error ingesting from SEC: {str(e)}")
            self.db.rollback()
            raise HTTPException(status_code=500, detail=str(e))
