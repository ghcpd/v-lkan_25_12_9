#!/bin/bash

# Setup script for annotation analysis system
set -e

echo "🔧 Setting up Annotation Conflict Analysis System..."

# Check Python installation
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
echo "✅ Python $PYTHON_VERSION found"

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
else
    echo "✅ Virtual environment already exists"
fi

# Activate virtual environment
source venv/bin/activate

# Upgrade pip
echo "📦 Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "📦 Installing dependencies..."
pip install -r requirements.txt

# Create output directory
mkdir -p output

echo ""
echo "✅ Setup complete!"
echo ""
echo "📝 Usage:"
echo "   1. Activate virtual environment: source venv/bin/activate"
echo "   2. Run analysis: python main.py tickets_label.jsonl"
echo "   3. Run tests: pytest tests/test_analysis.py -v"
echo ""
