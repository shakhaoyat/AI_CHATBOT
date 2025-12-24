# Smart RAG API - Setup Guide

## Quick Setup (Windows)

### 1. Install Python Dependencies

```powershell
# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Install Tesseract OCR

**Option A: Using Chocolatey**
```powershell
choco install tesseract
```

**Option B: Manual Installation**
1. Download from: https://github.com/UB-Mannheim/tesseract/wiki
2. Install to default location: `C:\Program Files\Tesseract-OCR`
3. Add to PATH or set in `.env`

### 3. Configure Environment

```powershell
# Copy example environment file
Copy-Item .env.example .env

# Edit .env and add your OpenAI API key
notepad .env
```

**Required settings in `.env`:**
```
OPENAI_API_KEY=your_actual_key_here
```

### 4. Test the Setup

```powershell
# Run quick start test
python quick_start.py
```

### 5. Start the API

```powershell
# Start FastAPI server
python main.py

# API will be available at:
# - Swagger docs: http://localhost:8000/docs
# - ReDoc: http://localhost:8000/redoc
```

### 6. Start the UI (Optional)

```powershell
# In a new terminal
streamlit run app_ui.py

# UI will be available at:
# http://localhost:8501
```

## Docker Setup (Alternative)

```powershell
# Build and start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## Troubleshooting

### Tesseract Not Found

If you get a Tesseract error, set the path in `.env`:

```
TESSERACT_CMD=C:\\Program Files\\Tesseract-OCR\\tesseract.exe
```

### OpenAI API Errors

Make sure your API key is valid and has credits:
- Check at: https://platform.openai.com/account/api-keys

### Memory Issues

For large files, reduce chunk size in `.env`:

```
CHUNK_SIZE=500
```

## Usage Examples

### Upload a Document

```powershell
curl -X POST "http://localhost:8000/upload" -F "file=@document.pdf"
```

### Query

```powershell
curl -X POST "http://localhost:8000/query" `
  -H "Content-Type: application/json" `
  -d '{"question": "What is this document about?", "top_k": 5}'
```

### List Files

```powershell
curl -X GET "http://localhost:8000/files"
```

## Support

For issues:
1. Check logs in `./logs/api.log`
2. Verify `.env` configuration
3. Ensure all dependencies are installed
4. Check OpenAI API status

---

For more details, see [README.md](README.md)
