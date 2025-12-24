@echo off
REM Quick setup script for Windows

echo ========================================
echo Smart RAG API - Quick Setup
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.9+ from https://python.org
    pause
    exit /b 1
)

echo [1/5] Creating virtual environment...
if not exist venv (
    python -m venv venv
    echo Virtual environment created
) else (
    echo Virtual environment already exists
)
echo.

echo [2/5] Activating virtual environment...
call venv\Scripts\activate.bat
echo.

echo [3/5] Installing dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)
echo.

echo [4/5] Setting up environment file...
if not exist .env (
    copy .env.example .env
    echo .env file created from .env.example
    echo IMPORTANT: Edit .env and add your OPENAI_API_KEY
) else (
    echo .env file already exists
)
echo.

echo [5/5] Creating data directories...
if not exist data mkdir data
if not exist data\uploads mkdir data\uploads
if not exist data\faiss_index mkdir data\faiss_index
if not exist logs mkdir logs
echo Data directories created
echo.

echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo Next steps:
echo 1. Edit .env file and add your OPENAI_API_KEY
echo 2. Install Tesseract OCR from: https://github.com/UB-Mannheim/tesseract/wiki
echo 3. Run: python quick_start.py (to test)
echo 4. Run: python main.py (to start API)
echo 5. Run: streamlit run app_ui.py (to start UI)
echo.
echo For detailed instructions, see SETUP_GUIDE.md
echo.
pause
