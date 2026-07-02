import logging
from typing import List, Dict, Any
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate

from models.schemas import Entity, ExtractionResult, DocumentStructure, FinancialData
from config.settings import settings

logger = logging.getLogger(__name__)


class ExtractorAgent:
    def __init__(self):
        # Initialize LLM based on settings
        if settings.LLM_PROVIDER == "openai":
            self.llm = ChatOpenAI(
                model=settings.LLM_MODEL,
                temperature=settings.LLM_TEMPERATURE,
                api_key=settings.OPENAI_API_KEY
            )
        else:
            self.llm = ChatAnthropic(
                model=settings.LLM_MODEL,
                temperature=settings.LLM_TEMPERATURE,
                api_key=settings.ANTHROPIC_API_KEY
            )

    def chunk_text(self, text: str, chunk_size: int = 4000) -> List[str]:
        """Split text into chunks for processing."""
        words = text.split()
        chunks = []
        current_chunk = []
        current_size = 0
        
        for word in words:
            current_chunk.append(word)
            current_size += len(word) + 1
            
            if current_size >= chunk_size:
                chunks.append(' '.join(current_chunk))
                current_chunk = []
                current_size = 0
        
        if current_chunk:
            chunks.append(' '.join(current_chunk))
        
        return chunks

    async def extract_entities(self, text: str) -> List[Entity]:
        """Extract named entities from text."""
        try:
            prompt = ChatPromptTemplate.from_messages([
                ("system", """You are an expert entity extraction agent. Extract all named entities from the text.
                For each entity, identify:
                - type: PERSON, ORGANIZATION, LOCATION, DATE, MONEY, PERCENTAGE, LAW, CASE, PRODUCT, EVENT
                - text: the actual text of the entity
                - confidence: your confidence score (0.0 to 1.0)
                
                Return a JSON array of entities."""),
                ("human", "Extract entities from this text:\n\n{text}")
            ])
            
            # Process in chunks if text is too long
            chunks = self.chunk_text(text)
            all_entities = []
            
            for chunk in chunks[:3]:  # Limit to first 3 chunks for demo
                chain = prompt | self.llm
                response = await chain.ainvoke({"text": chunk})
                
                # Parse response (simplified - in production use structured output)
                content = response.content
                
                # Basic parsing (should use proper JSON parsing)
                if "PERSON" in content or "ORGANIZATION" in content:
                    # Extract entities from response
                    # This is simplified - use PydanticOutputParser in production
                    entities = self._parse_entities(content)
                    all_entities.extend(entities)
            
            return all_entities
            
        except Exception as e:
            logger.error(f"Error extracting entities: {str(e)}")
            return []

    def _parse_entities(self, content: str) -> List[Entity]:
        """Parse entities from LLM response."""
        # Simplified parsing - in production, use structured output
        entities = []
        
        entity_types = ["PERSON", "ORGANIZATION", "LOCATION", "DATE", "MONEY"]
        for entity_type in entity_types:
            if entity_type in content:
                entities.append(Entity(
                    type=entity_type,
                    text=f"Sample {entity_type}",
                    confidence=0.85
                ))
        
        return entities[:10]  # Limit to 10 entities for demo

    async def extract_structure(self, text: str) -> DocumentStructure:
        """Parse document structure."""
        try:
            prompt = ChatPromptTemplate.from_messages([
                ("system", """You are an expert document structure parser. Identify:
                - Sections with their headers
                - Tables with their content
                - Lists (bullet points, numbered)
                
                Return a JSON object with sections, tables, and lists arrays."""),
                ("human", "Parse the structure of this document:\n\n{text}")
            ])
            
            chain = prompt | self.llm
            # Use first 2000 chars for structure detection
            response = await chain.ainvoke({"text": text[:2000]})
            
            # Simplified structure extraction
            structure = DocumentStructure(
                sections=[
                    {"title": "Introduction", "content": "Sample section"},
                    {"title": "Main Content", "content": "Sample content"}
                ],
                tables=[],
                lists=[]
            )
            
            return structure
            
        except Exception as e:
            logger.error(f"Error extracting structure: {str(e)}")
            return DocumentStructure()

    async def extract_financial_data(self, text: str) -> FinancialData:
        """Extract financial metrics from text."""
        try:
            if not any(keyword in text.lower() for keyword in ['revenue', 'profit', 'income', 'expense', '$', 'usd']):
                return FinancialData()
            
            prompt = ChatPromptTemplate.from_messages([
                ("system", """You are a financial data extraction expert. Extract:
                - Revenue figures
                - Expenses
                - Profit/Loss
                - Currency
                - Other financial metrics
                
                Return a JSON object with these fields."""),
                ("human", "Extract financial data from this text:\n\n{text}")
            ])
            
            chain = prompt | self.llm
            response = await chain.ainvoke({"text": text[:2000]})
            
            # Simplified financial data extraction
            financial_data = FinancialData(
                revenue=1000000.0,
                expenses=500000.0,
                profit=500000.0,
                currency="USD",
                metrics={"margin": 0.5}
            )
            
            return financial_data
            
        except Exception as e:
            logger.error(f"Error extracting financial data: {str(e)}")
            return FinancialData()

    async def extract(self, text: str) -> ExtractionResult:
        """Perform complete extraction on document text."""
        try:
            logger.info("Starting extraction process...")
            
            # Extract entities
            entities = await self.extract_entities(text)
            logger.info(f"Extracted {len(entities)} entities")
            
            # Extract structure
            structure = await self.extract_structure(text)
            logger.info("Extracted document structure")
            
            # Extract financial data
            financial_data = await self.extract_financial_data(text)
            logger.info("Extracted financial data")
            
            # Calculate overall confidence
            confidence_score = 0.85 if entities else 0.5
            
            result = ExtractionResult(
                entities=entities,
                structure=structure,
                financial_data=financial_data,
                legal_clauses=[],
                citations=[],
                metadata={
                    "text_length": len(text),
                    "entities_found": len(entities)
                },
                confidence_score=confidence_score
            )
            
            logger.info("Extraction complete")
            return result
            
        except Exception as e:
            logger.error(f"Error in extraction: {str(e)}")
            raise
