#!/usr/bin/env python3
"""
Simple startup script for running without Docker
This starts a local FastAPI server for testing
"""

import os
import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

print("="*80)
print("Document Synthesis & Analysis Agent - Standalone Mode")
print("="*80)
print()

# Check .env
env_file = Path(".env")
if not env_file.exists():
    print("❌ .env file not found!")
    print("   Run: copy .env.example .env")
    print("   Then edit .env and add your API key")
    sys.exit(1)

# Check for API key
env_content = env_file.read_text()
has_openai = "OPENAI_API_KEY=sk-" in env_content and "sk-your-openai-key-here" not in env_content
has_anthropic = "ANTHROPIC_API_KEY=sk-ant-" in env_content and "sk-ant-your-anthropic-key-here" not in env_content

if not (has_openai or has_anthropic):
    print("⚠️  WARNING: No API key configured in .env")
    print("   The system will start but LLM features won't work")
    print("   Add OPENAI_API_KEY or ANTHROPIC_API_KEY to .env")
    print()
    response = input("Continue anyway? (y/n): ")
    if response.lower() != 'y':
        sys.exit(0)

print("✅ Environment configured")
print()
print("⚠️  NOTE: Running in standalone mode without PostgreSQL and Redis")
print("   Some features will be limited:")
print("   - Documents won't persist (in-memory only)")
print("   - No background task queue")
print("   - No WebSocket updates")
print()
print("   For full functionality, use Docker:")
print("   docker-compose up -d")
print()
print("="*80)
print("Starting API server...")
print("="*80)
print()

# Create uploads directory
uploads_dir = backend_path / "uploads"
uploads_dir.mkdir(exist_ok=True)

# Start uvicorn
import uvicorn

try:
    uvicorn.run(
        "api.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
        log_level="info"
    )
except KeyboardInterrupt:
    print("\n\nServer stopped by user")
except Exception as e:
    print(f"\n❌ Error starting server: {e}")
    print("\nMake sure you have PostgreSQL and Redis running, or use Docker:")
    print("docker-compose up -d")
    sys.exit(1)
