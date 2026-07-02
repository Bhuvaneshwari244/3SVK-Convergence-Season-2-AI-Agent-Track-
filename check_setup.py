#!/usr/bin/env python3
"""
Setup Checker for Document Synthesis & Analysis Agent
Verifies that all prerequisites are in place
"""

import os
import sys
import subprocess


def print_header(text):
    """Print a formatted header."""
    print("\n" + "="*80)
    print(f"  {text}")
    print("="*80)


def check_file_exists(filepath, description):
    """Check if a file exists."""
    exists = os.path.exists(filepath)
    status = "✅" if exists else "❌"
    print(f"{status} {description}: {filepath}")
    return exists


def check_command_exists(command, description):
    """Check if a command is available."""
    try:
        subprocess.run([command, "--version"], capture_output=True, check=True)
        print(f"✅ {description} is installed")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print(f"❌ {description} is NOT installed")
        return False


def check_docker_running():
    """Check if Docker is running."""
    try:
        subprocess.run(["docker", "ps"], capture_output=True, check=True)
        print("✅ Docker is running")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("❌ Docker is NOT running")
        return False


def check_env_file():
    """Check .env file configuration."""
    if not os.path.exists(".env"):
        print("❌ .env file not found")
        print("   Run: copy .env.example .env")
        return False
    
    print("✅ .env file exists")
    
    # Check for API keys
    with open(".env", "r") as f:
        content = f.read()
    
    has_openai = "OPENAI_API_KEY=sk-" in content
    has_anthropic = "ANTHROPIC_API_KEY=sk-ant-" in content
    
    if has_openai or has_anthropic:
        print("✅ API key configured")
        return True
    else:
        print("⚠️  No API key found in .env")
        print("   Add OPENAI_API_KEY or ANTHROPIC_API_KEY")
        return False


def check_python_packages():
    """Check if Python packages are installed."""
    try:
        import fastapi
        import uvicorn
        import sqlalchemy
        import langchain
        print("✅ Python packages installed")
        return True
    except ImportError as e:
        print(f"❌ Missing Python packages: {e.name}")
        print("   Run: cd backend && pip install -r requirements.txt")
        return False


def main():
    """Run all checks."""
    print_header("Setup Checker - Document Synthesis & Analysis Agent")
    
    checks = []
    
    # Check project structure
    print_header("Project Structure")
    checks.append(check_file_exists("docker-compose.yml", "Docker Compose config"))
    checks.append(check_file_exists("backend/api/main.py", "Backend API"))
    checks.append(check_file_exists("backend/agents/extractor.py", "Extractor Agent"))
    checks.append(check_file_exists("backend/agents/synthesizer.py", "Synthesis Agent"))
    checks.append(check_file_exists("backend/requirements.txt", "Python requirements"))
    
    # Check prerequisites
    print_header("Prerequisites")
    checks.append(check_command_exists("python", "Python"))
    checks.append(check_command_exists("docker", "Docker"))
    checks.append(check_command_exists("docker-compose", "Docker Compose"))
    
    # Check Docker status
    print_header("Docker Status")
    checks.append(check_docker_running())
    
    # Check configuration
    print_header("Configuration")
    checks.append(check_env_file())
    
    # Check Python packages
    print_header("Python Packages")
    checks.append(check_python_packages())
    
    # Summary
    print_header("Summary")
    passed = sum(checks)
    total = len(checks)
    
    print(f"\nChecks passed: {passed}/{total}")
    
    if passed == total:
        print("\n🎉 All checks passed! You're ready to start.")
        print("\nNext steps:")
        print("1. Run: docker-compose up -d")
        print("2. Access API at: http://localhost:8000/docs")
        print("3. Or run: python test_system.py")
        return 0
    else:
        print("\n⚠️  Some checks failed. Please fix the issues above.")
        print("\nCommon fixes:")
        print("- Install Docker Desktop: https://www.docker.com/products/docker-desktop")
        print("- Install Python packages: cd backend && pip install -r requirements.txt")
        print("- Configure API key: copy .env.example .env and edit")
        return 1


if __name__ == "__main__":
    sys.exit(main())
