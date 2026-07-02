#!/usr/bin/env python3
"""
Demo script to test the agents without full infrastructure
This demonstrates the core functionality
"""

import asyncio
import sys
import os
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

async def demo_extraction():
    """Demonstrate the Extractor Agent."""
    print("\n" + "="*80)
    print("DEMO: Extractor Agent")
    print("="*80)
    
    try:
        from agents.extractor import ExtractorAgent
        from config.settings import settings
        
        # Check for API key
        if not settings.OPENAI_API_KEY and not settings.ANTHROPIC_API_KEY:
            print("\n⚠️  No API key found!")
            print("Edit .env and add:")
            print("  OPENAI_API_KEY=sk-your-key-here")
            print("  or")
            print("  ANTHROPIC_API_KEY=sk-ant-your-key-here")
            return False
        
        print(f"\n✓ Using {settings.LLM_PROVIDER.upper()} - {settings.LLM_MODEL}")
        
        # Sample document
        test_doc = """
        Apple Inc. Financial Results Q4 2023
        
        Apple Inc. announced record-breaking financial results for Q4 2023. 
        The company reported total revenue of $89.5 billion, representing an 
        8% increase year-over-year.
        
        Key Highlights:
        - iPhone revenue: $43.8 billion
        - Mac revenue: $7.6 billion  
        - Services revenue: $22.3 billion
        - Net income: $22.9 billion
        
        CEO Tim Cook stated: "We are pleased with our strong results and 
        continued momentum across all product categories."
        
        The company's headquarters in Cupertino, California employs over 
        160,000 people worldwide. Apple continues to invest heavily in 
        research and development, with R&D expenses reaching $7.5 billion 
        this quarter.
        
        Looking forward, Apple plans to launch new products in 2024, including 
        updates to the iPhone, iPad, and Mac lineups. The company remains 
        committed to its environmental goals and aims to be carbon neutral 
        across its entire supply chain by 2030.
        """
        
        print("\n📄 Test Document:")
        print("-" * 80)
        print(test_doc)
        print("-" * 80)
        
        print("\n🔍 Starting extraction...")
        print("   (This may take 10-30 seconds depending on the LLM)")
        
        extractor = ExtractorAgent()
        result = await extractor.extract(test_doc)
        
        print("\n✅ EXTRACTION COMPLETE!")
        print("="*80)
        
        print(f"\n📊 Entities Found: {len(result.entities)}")
        if result.entities:
            print("\n   Entity Type          | Text                | Confidence")
            print("   " + "-"*70)
            for entity in result.entities[:10]:  # Show first 10
                print(f"   {entity.type:20} | {entity.text:20} | {entity.confidence:.2%}")
        
        print(f"\n📐 Document Structure:")
        print(f"   - Sections: {len(result.structure.sections)}")
        print(f"   - Tables: {len(result.structure.tables)}")
        print(f"   - Lists: {len(result.structure.lists)}")
        
        if result.financial_data and result.financial_data.revenue:
            print(f"\n💰 Financial Data:")
            print(f"   - Revenue: ${result.financial_data.revenue:,.2f}")
            if result.financial_data.expenses:
                print(f"   - Expenses: ${result.financial_data.expenses:,.2f}")
            if result.financial_data.profit:
                print(f"   - Profit: ${result.financial_data.profit:,.2f}")
        
        print(f"\n📈 Overall Confidence: {result.confidence_score:.2%}")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


async def demo_synthesis():
    """Demonstrate the Synthesis Agent."""
    print("\n" + "="*80)
    print("DEMO: Synthesis Agent")
    print("="*80)
    
    try:
        from agents.synthesizer import SynthesisAgent
        from models.schemas import ExtractionResult, Entity, DocumentStructure, FinancialData
        from config.settings import settings
        
        # Check for API key
        if not settings.OPENAI_API_KEY and not settings.ANTHROPIC_API_KEY:
            print("\n⚠️  No API key found! Skipping synthesis demo.")
            return False
        
        # Create mock extractions (simulating processed documents)
        extraction1 = ExtractionResult(
            entities=[
                Entity(type="ORGANIZATION", text="Apple Inc.", confidence=0.95),
                Entity(type="PERSON", text="Tim Cook", confidence=0.90),
                Entity(type="MONEY", text="$89.5 billion", confidence=0.92),
                Entity(type="MONEY", text="$22.9 billion", confidence=0.90),
                Entity(type="LOCATION", text="Cupertino, California", confidence=0.88)
            ],
            structure=DocumentStructure(
                sections=[{"title": "Q4 Results", "content": "..."}]
            ),
            financial_data=FinancialData(
                revenue=89500000000.0,
                profit=22900000000.0,
                currency="USD"
            ),
            metadata={"document_name": "Apple Q4 2023"},
            confidence_score=0.92
        )
        
        extraction2 = ExtractionResult(
            entities=[
                Entity(type="ORGANIZATION", text="Microsoft Corporation", confidence=0.94),
                Entity(type="PERSON", text="Satya Nadella", confidence=0.88),
                Entity(type="MONEY", text="$56.5 billion", confidence=0.91),
                Entity(type="LOCATION", text="Redmond, Washington", confidence=0.85)
            ],
            structure=DocumentStructure(
                sections=[{"title": "Q4 Results", "content": "..."}]
            ),
            financial_data=FinancialData(
                revenue=56500000000.0,
                profit=21900000000.0,
                currency="USD"
            ),
            metadata={"document_name": "Microsoft Q4 2023"},
            confidence_score=0.91
        )
        
        print("\n📊 Synthesizing 2 financial documents...")
        print("   - Apple Inc. Q4 2023 Results")
        print("   - Microsoft Corporation Q4 2023 Results")
        
        print("\n🔄 Running synthesis...")
        print("   (This may take 10-30 seconds)")
        
        synthesizer = SynthesisAgent()
        result = await synthesizer.synthesize(
            [extraction1, extraction2],
            ["doc1", "doc2"]
        )
        
        print("\n✅ SYNTHESIS COMPLETE!")
        print("="*80)
        
        print("\n📝 Executive Summary:")
        print("-" * 80)
        print(result.executive_summary)
        print("-" * 80)
        
        if result.key_findings:
            print(f"\n🔑 Key Findings ({len(result.key_findings)}):")
            for i, finding in enumerate(result.key_findings, 1):
                print(f"   {i}. {finding}")
        
        if result.analysis:
            print(f"\n📈 Analysis:")
            if "entity_distribution" in result.analysis:
                print(f"   Entity Types Found:")
                for etype, count in list(result.analysis["entity_distribution"].items())[:5]:
                    print(f"      - {etype}: {count} occurrences")
            
            if "financial_summary" in result.analysis:
                fs = result.analysis["financial_summary"]
                print(f"\n   Financial Summary:")
                print(f"      - Total Revenue: ${fs.get('total_revenue', 0):,.0f}")
                print(f"      - Total Profit: ${fs.get('total_profit', 0):,.0f}")
        
        if result.recommendations:
            print(f"\n💡 Recommendations:")
            for i, rec in enumerate(result.recommendations, 1):
                print(f"   {i}. {rec}")
        
        print(f"\n📈 Overall Confidence: {result.confidence_score:.2%}")
        
        # Generate full report
        report_text = synthesizer.generate_report_text(result)
        print(f"\n📄 Full Report: {len(report_text)} characters")
        print("\nFirst 500 characters of report:")
        print("-" * 80)
        print(report_text[:500] + "...")
        print("-" * 80)
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


async def main():
    """Run the demo."""
    print("\n" + "="*80)
    print("Document Synthesis & Analysis Agent")
    print("AGENT DEMONSTRATION (No Database Required)")
    print("3SVK Convergence Season 2 - Track C")
    print("="*80)
    
    # Check environment
    env_file = Path(".env")
    if not env_file.exists():
        print("\n❌ .env file not found!")
        print("   Run: copy .env.example .env")
        print("   Then edit .env and add your API key")
        return
    
    env_content = env_file.read_text()
    has_openai = "OPENAI_API_KEY=sk-" in env_content and "sk-your-openai-key-here" not in env_content
    has_anthropic = "ANTHROPIC_API_KEY=sk-ant-" in env_content and "sk-ant-your-anthropic-key-here" not in env_content
    
    if not (has_openai or has_anthropic):
        print("\n⚠️  No API key configured!")
        print("   Edit .env and add:")
        print("      OPENAI_API_KEY=sk-your-key-here")
        print("   or")
        print("      ANTHROPIC_API_KEY=sk-ant-your-key-here")
        return
    
    print("\n✅ Environment configured")
    print("\nThis demo will showcase:")
    print("   1. Extractor Agent - Entity extraction from text")
    print("   2. Synthesis Agent - Multi-document analysis")
    print("\nBoth agents use LLM (GPT-4 or Claude) for processing.")
    print("\nPress Ctrl+C at any time to stop")
    
    input("\nPress Enter to start...")
    
    # Run demos
    results = []
    
    # Demo 1: Extraction
    try:
        result1 = await demo_extraction()
        results.append(("Extractor Agent", result1))
    except KeyboardInterrupt:
        print("\n\nDemo interrupted by user")
        return
    
    input("\n\nPress Enter to continue to Synthesis demo...")
    
    # Demo 2: Synthesis
    try:
        result2 = await demo_synthesis()
        results.append(("Synthesis Agent", result2))
    except KeyboardInterrupt:
        print("\n\nDemo interrupted by user")
        return
    
    # Summary
    print("\n" + "="*80)
    print("DEMO SUMMARY")
    print("="*80)
    
    for name, success in results:
        status = "✅ SUCCESS" if success else "❌ FAILED"
        print(f"{name:.<50} {status}")
    
    print("\n" + "="*80)
    print("Demo complete!")
    print("\nNext steps:")
    print("1. Install Docker Desktop: https://www.docker.com/products/docker-desktop")
    print("2. Run: docker-compose up -d")
    print("3. Access full API at: http://localhost:8000/docs")
    print("="*80)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\nDemo stopped by user")
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()
