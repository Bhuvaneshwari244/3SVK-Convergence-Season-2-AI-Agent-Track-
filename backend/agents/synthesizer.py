import logging
from typing import List, Dict, Any
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate

from models.schemas import ExtractionResult, SynthesisResult
from config.settings import settings

logger = logging.getLogger(__name__)


class SynthesisAgent:
    def __init__(self):
        # Initialize LLM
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

    async def analyze_documents(self, extractions: List[ExtractionResult]) -> Dict[str, Any]:
        """Analyze extracted data from multiple documents."""
        try:
            # Aggregate entity counts
            entity_types = {}
            for extraction in extractions:
                for entity in extraction.entities:
                    entity_types[entity.type] = entity_types.get(entity.type, 0) + 1
            
            # Identify patterns
            patterns = []
            if entity_types:
                most_common = max(entity_types.items(), key=lambda x: x[1])
                patterns.append({
                    "type": "entity_frequency",
                    "description": f"Most common entity type: {most_common[0]} ({most_common[1]} occurrences)"
                })
            
            # Financial analysis
            financial_totals = {
                "total_revenue": 0.0,
                "total_expenses": 0.0,
                "total_profit": 0.0
            }
            
            for extraction in extractions:
                if extraction.financial_data:
                    financial_totals["total_revenue"] += extraction.financial_data.revenue or 0
                    financial_totals["total_expenses"] += extraction.financial_data.expenses or 0
                    financial_totals["total_profit"] += extraction.financial_data.profit or 0
            
            analysis = {
                "entity_distribution": entity_types,
                "patterns": patterns,
                "financial_summary": financial_totals,
                "document_count": len(extractions)
            }
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error analyzing documents: {str(e)}")
            return {}

    async def generate_summary(self, extractions: List[ExtractionResult]) -> str:
        """Generate executive summary."""
        try:
            # Combine key information from extractions
            entity_texts = []
            for extraction in extractions[:3]:  # Limit to first 3
                for entity in extraction.entities[:5]:  # Top 5 entities per doc
                    entity_texts.append(f"{entity.type}: {entity.text}")
            
            context = "\n".join(entity_texts)
            
            prompt = ChatPromptTemplate.from_messages([
                ("system", """You are an expert business analyst. Create a concise executive summary 
                based on the extracted information from documents. Focus on:
                - Key entities and their relationships
                - Important findings
                - Financial highlights if present
                Keep it under 200 words."""),
                ("human", "Create an executive summary from these extracted entities:\n\n{context}")
            ])
            
            chain = prompt | self.llm
            response = await chain.ainvoke({"context": context})
            
            return response.content
            
        except Exception as e:
            logger.error(f"Error generating summary: {str(e)}")
            return "Executive summary generation failed. Please review the detailed analysis below."

    async def generate_recommendations(self, analysis: Dict[str, Any]) -> List[str]:
        """Generate recommendations based on analysis."""
        recommendations = []
        
        if analysis.get("financial_summary"):
            financial = analysis["financial_summary"]
            if financial.get("total_profit", 0) > 0:
                recommendations.append("Continue current profitable operations and explore growth opportunities.")
            else:
                recommendations.append("Review cost structure to improve profitability.")
        
        if analysis.get("document_count", 0) > 5:
            recommendations.append("Consider implementing automated monitoring for this high volume of documents.")
        
        if not recommendations:
            recommendations.append("Continue monitoring and analyzing incoming documents.")
        
        return recommendations

    async def cross_reference(self, extractions: List[ExtractionResult]) -> Dict[str, Any]:
        """Cross-reference information across documents."""
        try:
            # Find common entities across documents
            entity_map = {}
            
            for idx, extraction in enumerate(extractions):
                for entity in extraction.entities:
                    key = f"{entity.type}:{entity.text}"
                    if key not in entity_map:
                        entity_map[key] = []
                    entity_map[key].append(idx)
            
            # Find entities appearing in multiple documents
            cross_references = []
            for entity_key, doc_indices in entity_map.items():
                if len(doc_indices) > 1:
                    cross_references.append({
                        "entity": entity_key,
                        "document_count": len(doc_indices),
                        "documents": doc_indices
                    })
            
            return {
                "cross_references": cross_references[:10],  # Top 10
                "unique_entities": len(entity_map),
                "shared_entities": len([v for v in entity_map.values() if len(v) > 1])
            }
            
        except Exception as e:
            logger.error(f"Error in cross-referencing: {str(e)}")
            return {}

    async def synthesize(self, extractions: List[ExtractionResult], document_ids: List[str]) -> SynthesisResult:
        """Perform complete synthesis across documents."""
        try:
            logger.info(f"Starting synthesis for {len(extractions)} documents...")
            
            # Analyze documents
            analysis = await self.analyze_documents(extractions)
            logger.info("Document analysis complete")
            
            # Generate executive summary
            executive_summary = await self.generate_summary(extractions)
            logger.info("Executive summary generated")
            
            # Cross-reference
            cross_ref = await self.cross_reference(extractions)
            analysis["cross_references"] = cross_ref
            logger.info("Cross-referencing complete")
            
            # Generate recommendations
            recommendations = await self.generate_recommendations(analysis)
            logger.info("Recommendations generated")
            
            # Extract key findings
            key_findings = []
            if analysis.get("entity_distribution"):
                top_entities = sorted(
                    analysis["entity_distribution"].items(),
                    key=lambda x: x[1],
                    reverse=True
                )[:3]
                for entity_type, count in top_entities:
                    key_findings.append(f"Found {count} {entity_type} entities across documents")
            
            if analysis.get("financial_summary"):
                financial = analysis["financial_summary"]
                if financial.get("total_revenue", 0) > 0:
                    key_findings.append(
                        f"Total revenue across documents: ${financial['total_revenue']:,.2f}"
                    )
            
            # Build sources
            sources = [
                {
                    "document_id": doc_id,
                    "confidence": 0.9
                }
                for doc_id in document_ids
            ]
            
            # Calculate overall confidence
            confidence_score = sum(e.confidence_score for e in extractions) / len(extractions) if extractions else 0.5
            
            result = SynthesisResult(
                executive_summary=executive_summary,
                key_findings=key_findings,
                analysis=analysis,
                data_tables=[],
                recommendations=recommendations,
                sources=sources,
                confidence_score=confidence_score
            )
            
            logger.info("Synthesis complete")
            return result
            
        except Exception as e:
            logger.error(f"Error in synthesis: {str(e)}")
            raise

    def generate_report_text(self, synthesis: SynthesisResult) -> str:
        """Generate formatted report text."""
        report = []
        
        report.append("=" * 80)
        report.append("DOCUMENT SYNTHESIS REPORT")
        report.append("=" * 80)
        report.append("")
        
        report.append("EXECUTIVE SUMMARY")
        report.append("-" * 80)
        report.append(synthesis.executive_summary)
        report.append("")
        
        if synthesis.key_findings:
            report.append("KEY FINDINGS")
            report.append("-" * 80)
            for i, finding in enumerate(synthesis.key_findings, 1):
                report.append(f"{i}. {finding}")
            report.append("")
        
        if synthesis.analysis:
            report.append("ANALYSIS")
            report.append("-" * 80)
            report.append(f"Documents Analyzed: {synthesis.analysis.get('document_count', 0)}")
            
            if "financial_summary" in synthesis.analysis:
                report.append("\nFinancial Summary:")
                for key, value in synthesis.analysis["financial_summary"].items():
                    report.append(f"  - {key}: ${value:,.2f}")
            
            if "cross_references" in synthesis.analysis:
                cross_ref = synthesis.analysis["cross_references"]
                report.append(f"\nCross-References:")
                report.append(f"  - Unique entities: {cross_ref.get('unique_entities', 0)}")
                report.append(f"  - Shared entities: {cross_ref.get('shared_entities', 0)}")
            report.append("")
        
        if synthesis.recommendations:
            report.append("RECOMMENDATIONS")
            report.append("-" * 80)
            for i, rec in enumerate(synthesis.recommendations, 1):
                report.append(f"{i}. {rec}")
            report.append("")
        
        report.append("SOURCES")
        report.append("-" * 80)
        for source in synthesis.sources:
            report.append(f"Document ID: {source['document_id']} (Confidence: {source['confidence']:.2f})")
        report.append("")
        
        report.append("=" * 80)
        report.append(f"Confidence Score: {synthesis.confidence_score:.2f}")
        report.append("=" * 80)
        
        return "\n".join(report)
