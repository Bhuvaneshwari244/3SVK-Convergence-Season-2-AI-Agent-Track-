"""
Free version of Extractor Agent using regex and spaCy (no API costs)
"""

import logging
import re
from typing import List, Dict, Any

from models.schemas import Entity, ExtractionResult, DocumentStructure, FinancialData

logger = logging.getLogger(__name__)


class FreeExtractorAgent:
    """Extractor agent using free NLP tools instead of paid APIs."""
    
    def __init__(self):
        self.entity_patterns = {
            'ORGANIZATION': [
                r'\b[A-Z][a-zA-Z]+(?:\s+[A-Z][a-zA-Z]+)*(?:\s+(?:Inc|Corp|Corporation|Ltd|LLC|Company|Co))\.?\b',
                r'\b(?:Apple|Microsoft|Google|Amazon|Meta|Tesla|IBM|Intel|Oracle|Cisco|Adobe)\b'
            ],
            'PERSON': [
                r'\b(?:CEO|CFO|CTO|President|Chairman|Mr\.|Ms\.|Dr\.)\s+[A-Z][a-z]+\s+[A-Z][a-z]+\b',
                r'\b(?:Tim Cook|Satya Nadella|Sundar Pichai|Jeff Bezos|Elon Musk|Mark Zuckerberg)\b'
            ],
            'MONEY': [
                r'\$[\d,]+(?:\.\d{1,2})?\s*(?:billion|million|thousand|B|M|K)?\b',
                r'\b\d+(?:\.\d{1,2})?\s*(?:billion|million)\s+dollars?\b'
            ],
            'PERCENTAGE': [
                r'\b\d+(?:\.\d{1,2})?%\b',
                r'\b\d+(?:\.\d{1,2})?\s*percent\b'
            ],
            'DATE': [
                r'\b(?:Q[1-4]|quarter\s+[1-4])\s+\d{4}\b',
                r'\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4}\b',
                r'\b\d{4}\b'
            ],
            'LOCATION': [
                r'\b[A-Z][a-z]+,\s+[A-Z][a-z]+\b',
                r'\b(?:Cupertino|Redmond|Mountain View|Seattle|New York|San Francisco|Los Angeles)\b'
            ]
        }

    def extract_entities_regex(self, text: str) -> List[Entity]:
        """Extract entities using regex patterns."""
        entities = []
        
        for entity_type, patterns in self.entity_patterns.items():
            for pattern in patterns:
                matches = re.finditer(pattern, text, re.IGNORECASE)
                for match in matches:
                    entity = Entity(
                        type=entity_type,
                        text=match.group(0),
                        confidence=0.85,  # Fixed confidence for regex
                        start_pos=match.start(),
                        end_pos=match.end()
                    )
                    entities.append(entity)
        
        # Remove duplicates
        seen = set()
        unique_entities = []
        for entity in entities:
            key = (entity.type, entity.text.lower())
            if key not in seen:
                seen.add(key)
                unique_entities.append(entity)
        
        return unique_entities

    def extract_structure(self, text: str) -> DocumentStructure:
        """Extract document structure using simple parsing."""
        lines = text.split('\n')
        sections = []
        current_section = None
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Detect headers (ALL CAPS or Title Case)
            if line.isupper() or (line[0].isupper() and len(line.split()) <= 5):
                if current_section:
                    sections.append(current_section)
                current_section = {
                    'title': line,
                    'content': ''
                }
            elif current_section:
                current_section['content'] += line + ' '
        
        if current_section:
            sections.append(current_section)
        
        # Detect lists
        lists = []
        for line in lines:
            if re.match(r'^\s*[-*•]\s+', line):
                lists.append({'type': 'bullet', 'text': line.strip()})
            elif re.match(r'^\s*\d+\.\s+', line):
                lists.append({'type': 'numbered', 'text': line.strip()})
        
        return DocumentStructure(
            sections=sections,
            tables=[],  # Tables would need more complex parsing
            lists=lists
        )

    def extract_financial_data(self, text: str) -> FinancialData:
        """Extract financial figures from text."""
        financial = FinancialData()
        
        # Revenue patterns
        revenue_patterns = [
            r'revenue[:\s]+\$?([\d,]+(?:\.\d+)?)\s*(billion|million)',
            r'total revenue[:\s]+\$?([\d,]+(?:\.\d+)?)\s*(billion|million)',
        ]
        
        for pattern in revenue_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                amount = float(match.group(1).replace(',', ''))
                unit = match.group(2).lower()
                if unit == 'billion':
                    financial.revenue = amount * 1_000_000_000
                elif unit == 'million':
                    financial.revenue = amount * 1_000_000
                break
        
        # Profit/Income patterns
        profit_patterns = [
            r'(?:net income|profit)[:\s]+\$?([\d,]+(?:\.\d+)?)\s*(billion|million)',
        ]
        
        for pattern in profit_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                amount = float(match.group(1).replace(',', ''))
                unit = match.group(2).lower()
                if unit == 'billion':
                    financial.profit = amount * 1_000_000_000
                elif unit == 'million':
                    financial.profit = amount * 1_000_000
                break
        
        financial.currency = 'USD'
        
        return financial

    async def extract(self, text: str) -> ExtractionResult:
        """Perform complete extraction on document text."""
        try:
            logger.info("Starting FREE extraction (no API costs)...")
            
            # Extract entities
            entities = self.extract_entities_regex(text)
            logger.info(f"Extracted {len(entities)} entities using regex")
            
            # Extract structure
            structure = self.extract_structure(text)
            logger.info(f"Extracted structure: {len(structure.sections)} sections")
            
            # Extract financial data
            financial_data = self.extract_financial_data(text)
            if financial_data.revenue:
                logger.info(f"Extracted financial data: ${financial_data.revenue:,.0f}")
            
            # Calculate confidence
            confidence_score = 0.85 if entities else 0.5
            
            result = ExtractionResult(
                entities=entities,
                structure=structure,
                financial_data=financial_data,
                legal_clauses=[],
                citations=[],
                metadata={
                    "text_length": len(text),
                    "entities_found": len(entities),
                    "extraction_method": "regex-based (free)"
                },
                confidence_score=confidence_score
            )
            
            logger.info("FREE extraction complete!")
            return result
            
        except Exception as e:
            logger.error(f"Error in extraction: {str(e)}")
            raise
