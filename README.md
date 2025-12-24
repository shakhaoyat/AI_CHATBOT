# Smart RAG API - Multi-Document Question Answering System

A production-ready Retrieval-Augmented Generation (RAG) API that answers questions from any document type including PDFs, Word files, images (OCR), text files, CSVs, and SQLite databases.

## 🌟 Features

- **Multi-Format Support**: PDF, DOCX, TXT, CSV, SQLite, JPG, PNG
- **OCR Capabilities**: Extract text from images and scanned documents
- **Vector Search**: FAISS or ChromaDB for efficient similarity search
- **Advanced RAG**: Context-aware question answering using OpenAI/Claude
- **FastAPI**: High-performance async API with automatic documentation
- **Image Question Support**: Ask questions about images directly
- **Docker Ready**: Containerized for easy deployment
- **Streamlit UI**: Optional web interface for easy interaction

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- Tesseract OCR (for image processing)
- OpenAI API key

### Installation

1. **Clone the repository**
```bash
git clone <your-repo-url>
cd AI_Chatbot
```

2. **Install Tesseract OCR**

**Windows:**
```bash
# Download from: https://github.com/UB-Mannheim/tesseract/wiki
# Add to PATH or set TESSERACT_CMD in .env
```

**Linux:**
```bash
sudo apt-get install tesseract-ocr
```

**macOS:**
```bash
brew install tesseract
```

3. **Create virtual environment**
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

4. **Install dependencies**
```bash
pip install -r requirements.txt
```

5. **Configure environment**
```bash
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
```

### Running the API

```bash
# Start the FastAPI server
python main.py

# Or use uvicorn directly
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

API will be available at: `http://localhost:8000`
- Swagger docs: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### Running the Streamlit UI (Optional)

```bash
streamlit run app_ui.py
```

UI will be available at: `http://localhost:8501`

## 📖 API Usage

### 1. Upload a Document

```bash
curl -X POST "http://localhost:8000/upload" \
  -F "file=@document.pdf" \
  -F "metadata={\"source\": \"invoice\", \"date\": \"2024-01-01\"}"
```

Response:
```json
{
  "file_id": "abc123",
  "filename": "document.pdf",
  "file_type": "pdf",
  "chunks_created": 25,
  "status": "success",
  "message": "File processed and indexed successfully"
}
```

### 2. Query the Documents

**Text Question:**
```bash
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What are the payment terms in the invoice?",
    "file_id": "abc123",
    "top_k": 5
  }'
```

**Image-Based Question:**
```bash
# With base64 encoded image
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is written in this image?",
    "image_base64": "iVBORw0KGgoAAAANSUhEUgA...",
    "top_k": 3
  }'
```

Response:
```json
{
  "answer": "The payment terms are Net 30 days from invoice date...",
  "context": [
    {
      "text": "Payment Terms: Net 30 days...",
      "source": "invoice.pdf",
      "page": 2,
      "score": 0.92
    }
  ],
  "metadata": {
    "model": "gpt-4-turbo-preview",
    "tokens_used": 450,
    "processing_time": 1.2
  }
}
```

### 3. List Uploaded Files

```bash
curl -X GET "http://localhost:8000/files"
```

### 4. Delete a File

```bash
curl -X DELETE "http://localhost:8000/files/abc123"
```

## 🐳 Docker Deployment

### Build and Run

```bash
# Build the image
docker-compose build

# Start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

The API will be available at `http://localhost:8000`

## 🏗️ Architecture

```
AI_Chatbot/
├── app/
│   ├── api/
│   │   ├── __init__.py
│   │   ├── endpoints.py          # FastAPI routes
│   │   └── models.py             # Pydantic models
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py             # Configuration management
│   │   └── logging_config.py     # Logging setup
│   ├── parsers/
│   │   ├── __init__.py
│   │   ├── base.py               # Base parser interface
│   │   ├── pdf_parser.py         # PDF processing
│   │   ├── docx_parser.py        # Word documents
│   │   ├── image_parser.py       # OCR for images
│   │   ├── csv_parser.py         # CSV/Excel
│   │   └── db_parser.py          # SQLite databases
│   ├── services/
│   │   ├── __init__.py
│   │   ├── embedding_service.py  # Embeddings generation
│   │   ├── vector_store.py       # FAISS/ChromaDB
│   │   ├── rag_service.py        # RAG orchestration
│   │   └── llm_service.py        # LLM integration
│   └── utils/
│       ├── __init__.py
│       ├── chunking.py           # Text chunking
│       └── file_utils.py         # File operations
├── data/
│   ├── uploads/                  # Uploaded files
│   ├── faiss_index/              # Vector indices
│   └── metadata.json             # File metadata
├── tests/
│   └── test_api.py
├── .env.example
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── main.py                       # FastAPI app entry point
├── app_ui.py                     # Streamlit UI
├── requirements.txt
└── README.md
```

## 🔧 Configuration

Key environment variables in `.env`:

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | Your OpenAI API key | Required |
| `OPENAI_MODEL` | LLM model to use | `gpt-4-turbo-preview` |
| `CHUNK_SIZE` | Text chunk size | `1000` |
| `CHUNK_OVERLAP` | Overlap between chunks | `200` |
| `TOP_K_RESULTS` | Number of results to retrieve | `5` |
| `MAX_FILE_SIZE_MB` | Max upload size | `50` |

## 📝 Supported File Types

| Format | Extensions | Parser | Features |
|--------|-----------|---------|----------|
| PDF | `.pdf` | PyMuPDF, pdfplumber | Text extraction, OCR for scanned PDFs |
| Word | `.docx` | python-docx | Text, tables, formatting |
| Text | `.txt` | Native | Direct text reading |
| Images | `.jpg`, `.png`, `.jpeg` | pytesseract/EasyOCR | OCR text extraction |
| CSV/Excel | `.csv`, `.xlsx` | pandas | Tabular data |
| Database | `.db`, `.sqlite` | sqlite3 | Query all tables |

## 🎯 Example Use Cases

1. **Invoice Processing**: Upload invoices and ask "What is the total amount?" or "What are the payment terms?"

2. **Document Search**: Upload multiple documents and ask "What does the contract say about termination?"

3. **Image Analysis**: Upload a diagram or scanned document and ask "What are the main components shown?"

4. **Data Analysis**: Upload a CSV and ask "What are the top 5 products by revenue?"

5. **Database Queries**: Upload a SQLite database and ask natural language questions about the data

## 🧪 Testing

```bash
# Run tests
pytest tests/

# Test with sample files
python tests/test_api.py
```

## 🎨 Advanced Features

### Multi-Document Querying

Upload multiple documents and query across all of them:

```python
# Upload multiple files
for file in ["doc1.pdf", "doc2.docx", "doc3.txt"]:
    upload_file(file)

# Query without file_id to search all documents
query(question="What is the common theme across all documents?")
```

### Image + Text Multimodal

Combine image and text questions:

```python
{
  "question": "Compare the diagram in this image with the specifications in the document",
  "image_base64": "...",
  "file_id": "spec_document_id"
}
```

## 🛠️ Troubleshooting

### Tesseract Not Found

```bash
# Set the path in .env
TESSERACT_CMD=C:\\Program Files\\Tesseract-OCR\\tesseract.exe
```

### FAISS Installation Issues

```bash
# Use CPU version
pip install faiss-cpu

# Or GPU version (if CUDA available)
pip install faiss-gpu
```

### Memory Issues with Large Files

Adjust chunk size and batch processing:

```python
CHUNK_SIZE=500  # Smaller chunks
BATCH_SIZE=10   # Process in smaller batches
```

## 📊 Performance

- **Document Processing**: ~2-5 seconds per PDF page
- **Query Response**: ~1-3 seconds with GPT-4
- **Vector Search**: <100ms for 10,000 chunks
- **Concurrent Requests**: Supports async processing

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

MIT License - feel free to use this project for learning or commercial purposes.

## 🙏 Acknowledgments

- OpenAI for GPT models and embeddings
- FAISS by Facebook Research
- FastAPI framework
- LangChain for RAG utilities

## 📧 Support

For issues or questions:
- Open an issue on GitHub
- Check existing documentation
- Review API docs at `/docs` endpoint

---

Built with ❤️ using Python, FastAPI, and AI
