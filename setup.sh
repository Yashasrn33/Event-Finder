#!/bin/bash

# Event Concierge Agent - Setup Script
# This script helps you set up the project quickly

set -e  # Exit on error

echo ""
echo "╔═══════════════════════════════════════════════════════════════╗"
echo "║         EVENT CONCIERGE AGENT - SETUP SCRIPT                  ║"
echo "╚═══════════════════════════════════════════════════════════════╝"
echo ""

# Check Python version
echo "Checking Python version..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Error: Python 3 is not installed"
    echo "Please install Python 3.8 or higher"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1-2)
echo "✓ Found Python $PYTHON_VERSION"

# Check pip
echo ""
echo "Checking pip..."
if ! command -v pip3 &> /dev/null; then
    echo "❌ Error: pip is not installed"
    exit 1
fi
echo "✓ pip is available"

# Install dependencies
echo ""
echo "Installing dependencies..."
pip3 install -r requirements.txt

# Download spaCy model
echo ""
echo "Downloading spaCy language model..."
python3 -m spacy download en_core_web_sm

# Create .env file if it doesn't exist
echo ""
if [ -f ".env" ]; then
    echo "✓ .env file already exists"
else
    echo "Creating .env file from template..."
    cp env.example .env
    echo "✓ Created .env file"
    echo ""
    echo "⚠️  IMPORTANT: Edit .env and add your SERP_API_KEY"
    echo "   Get a free key at: https://serpapi.com/"
fi

# Run configuration validation
echo ""
echo "Validating configuration..."
python3 config.py

# Success message
echo ""
echo "╔═══════════════════════════════════════════════════════════════╗"
echo "║                    SETUP COMPLETE! ✅                          ║"
echo "╚═══════════════════════════════════════════════════════════════╝"
echo ""
echo "Next steps:"
echo ""
echo "1. Add your SerpAPI key to .env file:"
echo "   SERP_API_KEY=your_key_here"
echo "   (Get a free key at https://serpapi.com/)"
echo ""
echo "2. Test the NLP parser (no API key needed):"
echo "   python3 test_example.py"
echo ""
echo "3. Try a real query:"
echo "   python3 example.py \"Find AI meetups in Boston\""
echo ""
echo "4. Start the API server:"
echo "   python3 app.py"
echo "   Then visit: http://localhost:8000/docs"
echo ""
echo "For more information, see:"
echo "  • QUICKSTART.md - Quick setup guide"
echo "  • README.md - Full documentation"
echo "  • API.md - API reference"
echo ""

