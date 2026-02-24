@echo off
REM Quick Start Script for RAG Q&A App (Windows)
REM This script sets up the local environment and runs the app

echo 🚀 RAG Q&A App - Quick Start
echo ================================
echo.

REM Check Python version
echo 📋 Checking Python version...
python --version
echo.

REM Check if virtual environment exists
if not exist "venv" (
    echo 📦 Creating virtual environment...
    python -m venv venv
    echo    ✅ Virtual environment created
) else (
    echo ✅ Virtual environment already exists
)
echo.

REM Activate virtual environment
echo 🔧 Activating virtual environment...
call venv\Scripts\activate.bat
echo.

REM Install dependencies
echo 📥 Installing dependencies...
pip install -r requirements.txt --quiet
echo    ✅ Dependencies installed
echo.

REM Check for .env file
if not exist ".env" (
    echo ⚠️  No .env file found!
    echo    Creating .env from template...
    copy .env.example .env
    echo    ⚠️  Please edit .env and add your API keys before running the app
    echo.
    echo    Required:
    echo    - GROQ_API_KEY (get from https://console.groq.com^)
    echo    - HF_TOKEN (optional, from https://huggingface.co/settings/tokens^)
    echo.
    pause
) else (
    echo ✅ .env file found
)
echo.

REM Create CV directory if it doesn't exist
if not exist "CV" (
    echo 📁 Creating CV directory for PDF documents...
    mkdir CV
    echo    ⚠️  Please add your PDF documents to the CV folder
    echo.
) else (
    echo ✅ CV directory exists
)
echo.

REM Run the app
echo 🎉 Starting Streamlit app...
echo.
echo ================================
echo App will open in your browser at: http://localhost:8501
echo Press Ctrl+C to stop the app
echo ================================
echo.

streamlit run app.py
