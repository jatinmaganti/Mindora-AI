#!/usr/bin/env python3
"""
Test Setup Script for Personalized AI Tutor

This script verifies that all required dependencies are installed
and the system is properly configured.
"""

import sys
import os
from importlib import import_module

def test_imports():
    """Test if all required packages can be imported."""
    required_packages = [
        'flask',
        'langchain',
        'langchain_groq',
        'sentence_transformers',
        'faiss',
        'python_dotenv',
        'PyPDF2',
        'docx',
        'pandas',
        'werkzeug'
    ]
    
    print("Testing package imports...")
    failed_imports = []
    
    for package in required_packages:
        try:
            import_module(package)
            print(f"✅ {package}")
        except ImportError as e:
            print(f"❌ {package}: {e}")
            failed_imports.append(package)
    
    return failed_imports

def test_environment():
    """Test environment configuration."""
    print("\nTesting environment configuration...")
    
    # Check if .env file exists
    if os.path.exists('.env'):
        print("✅ .env file found")
    else:
        print("⚠️  .env file not found - you'll need to create one")
        print("   Copy env_example.txt to .env and add your Groq API key")
    
    # Check for Groq API key
    from dotenv import load_dotenv
    load_dotenv()
    
    api_key = os.getenv('GROQ_API_KEY')
    if api_key and api_key != 'your_groq_api_key_here':
        print("✅ GROQ_API_KEY found in environment")
    else:
        print("❌ GROQ_API_KEY not found or not set")
        print("   Please add your Groq API key to the .env file")

def test_directories():
    """Test if required directories exist."""
    print("\nTesting directory structure...")
    
    required_dirs = [
        'app',
        'templates', 
        'static',
        'static/css',
        'static/js',
        'data',
        'uploads'
    ]
    
    for directory in required_dirs:
        if os.path.exists(directory):
            print(f"✅ {directory}/")
        else:
            print(f"❌ {directory}/ - missing")

def test_files():
    """Test if required files exist."""
    print("\nTesting required files...")
    
    required_files = [
        'app.py',
        'requirements.txt',
        'README.md',
        'app/__init__.py',
        'app/routes.py',
        'app/rag_chain.py',
        'app/vector_store.py',
        'app/document_processor.py',
        'templates/index.html',
        'static/css/style.css',
        'static/js/app.js',
        'data/sample_lesson.txt'
    ]
    
    for file in required_files:
        if os.path.exists(file):
            print(f"✅ {file}")
        else:
            print(f"❌ {file} - missing")

def main():
    """Run all tests."""
    print("🧪 Personalized AI Tutor - Setup Test")
    print("=" * 50)
    
    # Test imports
    failed_imports = test_imports()
    
    # Test environment
    test_environment()
    
    # Test directories
    test_directories()
    
    # Test files
    test_files()
    
    print("\n" + "=" * 50)
    
    if failed_imports:
        print(f"❌ Setup incomplete: {len(failed_imports)} packages failed to import")
        print("   Run: pip install -r requirements.txt")
        return False
    else:
        print("✅ Setup looks good!")
        print("\nNext steps:")
        print("1. Create a .env file with your Groq API key")
        print("2. Run: python app.py")
        print("3. Open http://localhost:5000 in your browser")
        return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 