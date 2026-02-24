#!/bin/bash

# Quick Start Script for RAG Q&A App
# This script sets up the local environment and runs the app

echo "🚀 RAG Q&A App - Quick Start"
echo "================================"
echo ""

# Check Python version
echo "📋 Checking Python version..."
python_version=$(python3 --version 2>&1)
echo "   Found: $python_version"
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
    echo "   ✅ Virtual environment created"
else
    echo "✅ Virtual environment already exists"
fi
echo ""

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate
echo ""

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt --quiet
echo "   ✅ Dependencies installed"
echo ""

# Check for .env file
if [ ! -f ".env" ]; then
    echo "⚠️  No .env file found!"
    echo "   Creating .env from template..."
    cp .env.example .env
    echo "   ⚠️  Please edit .env and add your API keys before running the app"
    echo ""
    echo "   Required:"
    echo "   - GROQ_API_KEY (get from https://console.groq.com)"
    echo "   - HF_TOKEN (optional, from https://huggingface.co/settings/tokens)"
    echo ""
    read -p "Press Enter to continue after adding API keys..."
else
    echo "✅ .env file found"
fi
echo ""

# Create CV directory if it doesn't exist
if [ ! -d "CV" ]; then
    echo "📁 Creating CV directory for PDF documents..."
    mkdir CV
    echo "   ⚠️  Please add your PDF documents to the CV folder"
    echo ""
else
    echo "✅ CV directory exists"
    pdf_count=$(ls -1 CV/*.pdf 2>/dev/null | wc -l)
    echo "   Found $pdf_count PDF document(s)"
fi
echo ""

# Run the app
echo "🎉 Starting Streamlit app..."
echo ""
echo "================================"
echo "App will open in your browser at: http://localhost:8501"
echo "Press Ctrl+C to stop the app"
echo "================================"
echo ""

streamlit run app.py
