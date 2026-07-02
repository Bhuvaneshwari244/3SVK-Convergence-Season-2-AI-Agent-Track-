"""
Free version of Synthesis Agent using template-based generation (no API costs)
"""

import logging
from typing import List, Dict, Any
from collections import Counter

from models.schemas import ExtractionResult, SynthesisResult

logger = logging.getLogger(__name__)


class FreeSynthesisAgent:
    """Synthesis agent using templates instead of paid LLM APIs."""
    
    def __init__(self):
        pass

    def analyze_documents(self, extractions: List[ExtractionResult]) -> Dict[str, Any]:
        """Analyze extracted data from multiple documents."""
        try:
            # Aggregate entity counts
            entity_types = Counter()
            all_entities = []
            
            for extraction in extractions:
                for entity in extraction.entities:
                    entity_types[entity.type] += 1
                    all_entities.append(entity)
            
            # Identify patterns
            patterns = []
            if entity_types:
                most_common = entity_types.most_common(3)
                for etype, count in most_common:
                    patterns.append({
                        "type": "entity_frequency",
                        "description": f"Found {count} {etype} entities across documents"
                    })
            
            # Financial analysis
            financial_totals = {
                "total_revenue": 0.0,
                "total_expenses": 0.0,
                "total_profit": 0.0,
                "documents_with_financial_data": 0
            }
            
            for extraction in extractions:
                if extraction.financial_data:
                    if extraction.financial_data.revenue:
                        financial_totals["total_revenue"] += extraction.financial_data.revenue
                        financial_totals["documents_with_financial_data"] += 1
                    if extraction.financial_data.expenses:
                        financial_totals["total_expenses"] += extraction.financial_data.expenses
                    if extraction.financial_data.profit:
                        financial_totals["total_profit"] += extraction.financial_data.profit
            
            analysis = {
                "entity_distribution": dict(entity_types),
                "patterns": patterns,
                "financial_summary": financial_totals,
                "document_count": len(extractions),
                "total_entities": len(all_entities)
            }
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error analyzing documents: {str(e)}")
            return {}

    def generate_summary_template(self, extractions: List[ExtractionResult], analysis: Dict[str, Any]) -> str:
        """Generate executive summary using templates."""
        
        doc_count = analysis.get("document_count", 0)
        total_entities = analysis.get("total_entities", 0)
        entity_dist = analysis.get("entity_distribution", {})
        financial = analysis.get("financial_summary", {})
        
        summary_parts = []
        
        # Opening
        summary_parts.append(f"This analysis covers {doc_count} document(s) with a total of {total_entities} extracted entities.")
        
        # Entity summary
        if entity_dist:
            top_types = sorted(entity_dist.items(), key=lambda x: x[1], reverse=True)[:3]
            types_str = ", ".join([f"{count} {etype}" for etype, count in top_types])
            summary_parts.append(f"The most prominent entity types are: {types_str}.")
        
        # Financial summary
        if financial.get("total_revenue", 0) > 0:
            revenue = financial["total_revenue"]
            summary_parts.append(f"Combined revenue across documents totals ${revenue:,.0f} USD.")
        
        if financial.get("total_profit", 0) > 0:
            profit = financial["total_profit"]
            margin = (profit / financial["total_revenue"] * 100) if financial.get("total_revenue") else 0
            summary_parts.append(f"Total profit amounts to ${profit:,.0f} USD, representing a {margin:.1f}% profit margin.")
        
        # Organizations mentioned
        org_entities = [e for extraction in extractions for e in extraction.entities if e.type == "ORGANIZATION"]
        if org_entities:
            unique_orgs = list(set([e.text for e in org_entities]))[:5]
            if len(unique_orgs) == 1:
                summary_parts.append(f"The primary organization discussed is {unique_orgs[0]}.")
            else:
                summary_parts.append(f"Key organizations include: {', '.join(unique_orgs)}.")
        
        # Closing
        summary_parts.append("This synthesis provides a comprehensive overview of the key information extracted from the analyzed documents.")
        
        return " ".join(summary_parts)

    def generate_recommendations(self, analysis: Dict[str, Any]) -> List[str]:
        """Generate recommendations based on analysis."""
        recommendations = []
        
        financial = analysis.get("financial_summary", {})
        
        # Financial recommendations
        if financial.get("total_profit", 0) > 0:
            recommendations.append("Continue monitoring profitability trends and identify opportunities for growth.")
        
        if financial.get("total_revenue", 0) > 0:
            profit = financial.get("total_profit", 0)
            revenue = financial["total_revenue"]
            if profit > 0:
                margin = (profit / revenue) * 100
                if margin > 20:
                    recommendations.append("Strong profit margins indicate healthy operations; consider reinvestment opportunities.")
                else:
                    recommendations.append("Review operational efficiency to improve profit margins.")
        
        # Entity-based recommendations
        entity_count = analysis.get("total_entities", 0)
        if entity_count > 50:
            recommendations.append("High entity count suggests complex documentation; implement automated monitoring systems.")
        
        # Document count recommendations
        doc_count = analysis.get("document_count", 0)
        if doc_count >= 5:
            recommendations.append("Consider periodic synthesis reports to track trends across multiple documents.")
        
        if not recommendations:
            recommendations.append("Continue regular document analysis to maintain comprehensive insights.")
        
        return recommendations

    def cross_reference(self, extractions: List[ExtractionResult]) -> Dict[str, Any]:
        """Cross-reference information across documents."""
        try:
            # Find common entities across documents
            entity_map = {}
            
            for idx, extraction in enumerate(extractions):
                for entity in extraction.entities:
                    key = f"{entity.type}:{entity.text.lower()}"
                    if key not in entity_map:
                        entity_map[key] = []
                    entity_map[key].append(idx)
            
            # Find entities appearing in multiple documents
            cross_references = []
            for entity_key, doc_indices in entity_map.items():
                if len(doc_indices) > 1:
                    etype, text = entity_key.split(":", 1)
                    cross_references.append({
                        "type": etype,
                        "text": text,
                        "document_count": len(doc_indices),
                        "documents": doc_indices
                    })
            
            # Sort by frequency
            cross_references.sort(key=lambda x: x["document_count"], reverse=True)
            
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
            logger.info(f"Starting FREE synthesis for {len(extractions)} documents...")
            
            # Analyze documents
            analysis = self.analyze_documents(extractions)
            logger.info("Document analysis complete")
            
            # Generate executive summary
            executive_summary = self.generate_summary_template(extractions, analysis)
            logger.info("Executive summary generated")
            
            # Cross-reference
            cross_ref = self.cross_reference(extractions)
            analysis["cross_references"] = cross_ref
            logger.info("Cross-referencing complete")
            
            # Generate recommendations
            recommendations = self.generate_recommendations(analysis)
            logger.info("Recommendations generated")
            
            # Extract key findings
            key_findings = []
            
            # Entity findings
            entity_dist = analysis.get("entity_distribution", {})
            for etype, count in sorted(entity_dist.items(), key=lambda x: x[1], reverse=True)[:5]:
                key_findings.append(f"Identified {count} {etype} entities across all documents")
            
            # Financial findings
            financial = analysis.get("financial_summary", {})
            if financial.get("total_revenue", 0) > 0:
                key_findings.append(f"Combined revenue: ${financial['total_revenue']:,.0f} USD")
            if financial.get("total_profit", 0) > 0:
                key_findings.append(f"Combined profit: ${financial['total_profit']:,.0f} USD")
            
            # Cross-reference findings
            if cross_ref.get("shared_entities", 0) > 0:
                key_findings.append(f"{cross_ref['shared_entities']} entities appear in multiple documents")
            
            # Build sources
            sources = [
                {
                    "document_id": doc_id,
                    "confidence": 0.85,
                    "method": "regex-based extraction"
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
            
            logger.info("FREE synthesis complete!")
            return result
            
        except Exception as e:
            logger.error(f"Error in synthesis: {str(e)}")
            raise

    def generate_report_text(self, synthesis: SynthesisResult) -> str:
        """Generate formatted report text."""
        report = []
        
        report.append("=" * 80)
        report.append("DOCUMENT SYNTHESIS REPORT")
        report.append("Generated using FREE AI (no API costs)")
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
            report.append(f"Total Entities Extracted: {synthesis.analysis.get('total_entities', 0)}")
            
            if "financial_summary" in synthesis.analysis:
                fs = synthesis.analysis["financial_summary"]
                if fs.get("total_revenue", 0) > 0:
                    report.append("\nFinancial Summary:")
                    report.append(f"  - Total Revenue: ${fs.get('total_revenue', 0):,.0f}")
                    if fs.get("total_profit", 0) > 0:
                        report.append(f"  - Total Profit: ${fs.get('total_profit', 0):,.0f}")
                        margin = (fs['total_profit'] / fs['total_revenue'] * 100) if fs['total_revenue'] > 0 else 0
                        report.append(f"  - Profit Margin: {margin:.1f}%")
            
            if "cross_references" in synthesis.analysis:
                cross_ref = synthesis.analysis["cross_references"]
                if cross_ref.get("shared_entities", 0) > 0:
                    report.append(f"\nCross-References:")
                    report.append(f"  - Unique entities: {cross_ref.get('unique_entities', 0)}")
                    report.append(f"  - Shared across documents: {cross_ref.get('shared_entities', 0)}")
            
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
        report.append(f"Overall Confidence Score: {synthesis.confidence_score:.2%}")
        report.append("Extraction Method: Regex-based pattern matching (FREE)")
        report.append("=" * 80)
        
        return "\n".join(report)
