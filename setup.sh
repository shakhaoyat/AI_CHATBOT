# Quick setup script for Linux/macOS

echo "========================================"
echo "Smart RAG API - Quick Setup"
echo "========================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.9+ from https://python.org"
    exit 1
fi

echo "[1/5] Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "Virtual environment created"
else
    echo "Virtual environment already exists"
fi
echo ""

echo "[2/5] Activating virtual environment..."
source venv/bin/activate
echo ""

echo "[3/5] Installing dependencies..."
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to install dependencies"
    exit 1
fi
echo ""

echo "[4/5] Setting up environment file..."
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo ".env file created from .env.example"
    echo "IMPORTANT: Edit .env and add your OPENAI_API_KEY"
else
    echo ".env file already exists"
fi
echo ""

echo "[5/5] Creating data directories..."
mkdir -p data/uploads data/faiss_index logs
echo "Data directories created"
echo ""

echo "========================================"
echo "Setup Complete!"
echo "========================================"
echo ""
echo "Next steps:"
echo "1. Edit .env file and add your OPENAI_API_KEY"
echo "2. Install Tesseract OCR:"
echo "   - Ubuntu/Debian: sudo apt-get install tesseract-ocr"
echo "   - macOS: brew install tesseract"
echo "3. Run: python quick_start.py (to test)"
echo "4. Run: python main.py (to start API)"
echo "5. Run: streamlit run app_ui.py (to start UI)"
echo ""
echo "For detailed instructions, see SETUP_GUIDE.md"
echo ""
