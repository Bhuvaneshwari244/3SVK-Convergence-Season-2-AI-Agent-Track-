#!/usr/bin/env python3
"""Quick readiness check"""

import sys
from pathlib import Path

print("="*60)
print("Readiness Check")
print("="*60)

# Check .env
env_file = Path(".env")
if not env_file.exists():
    print("❌ .env file not found")
    print("   Run: copy .env.example .env")
    sys.exit(1)

print("✓ .env file exists")

# Check for API key
env_content = env_file.read_text()
has_openai = "OPENAI_API_KEY=sk-" in env_content and "sk-your-openai-key-here" not in env_content
has_anthropic = "ANTHROPIC_API_KEY=sk-ant-" in env_content and "sk-ant-your-anthropic-key-here" not in env_content

if not (has_openai or has_anthropic):
    print("❌ No API key configured")
    print("\n📝 TO FIX:")
    print("   1. Open .env in a text editor")
    print("   2. Find: OPENAI_API_KEY=sk-your-openai-key-here")
    print("   3. Replace with your actual OpenAI key")
    print("   4. Save the file")
    print("\nGet an API key at: https://platform.openai.com/api-keys")
    sys.exit(1)

if has_openai:
    print("✓ OpenAI API key configured")
if has_anthropic:
    print("✓ Anthropic API key configured")

# Check backend exists
if not Path("backend").exists():
    print("❌ backend directory not found")
    sys.exit(1)

print("✓ Backend code exists")

# Check key files
key_files = [
    "backend/agents/extractor.py",
    "backend/agents/synthesizer.py",
    "backend/api/main.py"
]

for f in key_files:
    if Path(f).exists():
        print(f"✓ {f}")
    else:
        print(f"❌ {f} missing")

print("\n" + "="*60)
print("✅ READY TO RUN!")
print("="*60)
print("\nRun the demo with:")
print("   py demo_agents.py")
print("\nOr read:")
print("   SETUP_INSTRUCTIONS.md")
print("="*60)
