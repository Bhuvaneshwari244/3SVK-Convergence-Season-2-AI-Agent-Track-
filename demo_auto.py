#!/usr/bin/env python3
"""
Automatic demo (no user input required)
"""

import asyncio
import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

async def run_demo():
    """Run the complete demo automatically."""
    print("\n" + "="*80)
    print("Document Synthesis & Analysis Agent")
    print("AUTOMATIC DEMO (No user input required)")
    print("3SVK Convergence Season 2 - Track C")
    print("="*80)
    
    # Demo Extraction
    print("\n" + "="*80)
    print("DEMO 1: Extractor Agent")
    print("="*80)
    
    try:
        from agents.extractor import ExtractorAgent
        from config.settings import settings
        
        print(f"\n✓ Using {settings.LLM_PROVIDER.upper()} - {settings.LLM_MODEL}")
        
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
        160,000 people worldwide.
        """
        
        print("\n📄 Sample Document: Apple Inc. Q4 2023 Financial Results")
        print("\n🔍 Extracting entities... (this takes 10-20 seconds)")
        
        extractor = ExtractorAgent()
        result = await extractor.extract(test_doc)
        
        print("\n✅ EXTRACTION COMPLETE!")
        print(f"\n📊 Results:")
        print(f"   - Entities found: {len(result.entities)}")
        print(f"   - Confidence score: {result.confidence_score:.2%}")
        
        if result.entities:
            print(f"\n   Top entities:")
            for entity in result.entities[:5]:
                print(f"      • {entity.type}: {entity.text} ({entity.confidence:.0%})")
        
        print("\n" + "="*80)
        print("DEMO 2: Synthesis Agent")
        print("="*80)
        
        from agents.synthesizer import SynthesisAgent
        from models.schemas import ExtractionResult, Entity, DocumentStructure, FinancialData
        
        # Mock data for synthesis
        extraction1 = ExtractionResult(
            entities=[
                Entity(type="ORGANIZATION", text="Apple Inc.", confidence=0.95),
                Entity(type="PERSON", text="Tim Cook", confidence=0.90),
                Entity(type="MONEY", text="$89.5 billion", confidence=0.92)
            ],
            structure=DocumentStructure(),
            financial_data=FinancialData(revenue=89500000000.0, profit=22900000000.0),
            metadata={},
            confidence_score=0.92
        )
        
        extraction2 = ExtractionResult(
            entities=[
                Entity(type="ORGANIZATION", text="Microsoft", confidence=0.94),
                Entity(type="PERSON", text="Satya Nadella", confidence=0.88)
            ],
            structure=DocumentStructure(),
            financial_data=FinancialData(revenue=56500000000.0, profit=21900000000.0),
            metadata={},
            confidence_score=0.91
        )
        
        print("\n📊 Synthesizing 2 documents...")
        print("   - Apple Q4 2023")
        print("   - Microsoft Q4 2023")
        print("\n🔄 Running synthesis... (this takes 10-20 seconds)")
        
        synthesizer = SynthesisAgent()
        synthesis = await synthesizer.synthesize([extraction1, extraction2], ["doc1", "doc2"])
        
        print("\n✅ SYNTHESIS COMPLETE!")
        print(f"\n📝 Executive Summary:")
        print(f"   {synthesis.executive_summary[:200]}...")
        
        print(f"\n🔑 Key Findings:")
        for finding in synthesis.key_findings[:3]:
            print(f"   • {finding}")
        
        print(f"\n💡 Recommendations:")
        for rec in synthesis.recommendations[:2]:
            print(f"   • {rec}")
        
        print(f"\n📈 Confidence: {synthesis.confidence_score:.2%}")
        
        print("\n" + "="*80)
        print("✅ DEMO COMPLETE!")
        print("="*80)
        print("\nBoth agents working successfully!")
        print("\n✓ Extractor Agent: Entity extraction with LLM")
        print("✓ Synthesis Agent: Multi-document analysis")
        print("✓ Data integrity: Confidence scoring")
        print("✓ Real LLM: OpenAI GPT-4")
        
        print("\n" + "="*80)
        print("Next Steps:")
        print("="*80)
        print("\n1. For full API system:")
        print("   - Install Docker Desktop")
        print("   - Run: docker-compose up -d")
        print("   - Access: http://localhost:8000/docs")
        
        print("\n2. For competition demo:")
        print("   - Show this extraction & synthesis")
        print("   - Highlight multi-agent coordination")
        print("   - Emphasize data integrity")
        print("   - Show the code in backend/agents/")
        
        print("\n3. Read documentation:")
        print("   - README.md - Overview")
        print("   - IMPLEMENTATION_GUIDE.md - Full guide")
        print("   - PROJECT_SUMMARY.md - Competition summary")
        
        print("\n" + "="*80)
        print("🏆 Your system is COMPETITION READY!")
        print("="*80)
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    try:
        success = asyncio.run(run_demo())
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nDemo interrupted")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        sys.exit(1)
