# System Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                         SMART RAG API SYSTEM                         │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│                          CLIENT LAYER                                │
├─────────────────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐             │
│  │   Web UI     │  │  REST Client │  │  Mobile App  │             │
│  │  (Streamlit) │  │  (curl/SDK)  │  │   (Future)   │             │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘             │
│         │                 │                  │                      │
└─────────┼─────────────────┼──────────────────┼──────────────────────┘
          │                 │                  │
          └─────────────────┴──────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────────┐
│                          API LAYER (FastAPI)                         │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌────────────┐  ┌────────────┐  ┌──────────┐  ┌──────────────┐  │
│  │ POST       │  │ POST       │  │   GET    │  │   DELETE     │  │
│  │ /upload    │  │ /query     │  │  /files  │  │ /files/{id}  │  │
│  └─────┬──────┘  └─────┬──────┘  └────┬─────┘  └──────┬───────┘  │
│        │               │              │                │           │
│        │               │              │                │           │
│        ▼               ▼              ▼                ▼           │
│  ┌──────────────────────────────────────────────────────────────┐ │
│  │              Pydantic Models & Validation                    │ │
│  └──────────────────────────────────────────────────────────────┘ │
│                                                                     │
└──────────────────────┬──────────────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      SERVICE LAYER                                   │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌───────────────────────────────────────────────────────────────┐ │
│  │                    RAG Service                                 │ │
│  │  ┌──────────────────────────────────────────────────────────┐ │ │
│  │  │  • Document Processing Pipeline                          │ │ │
│  │  │  • Query Orchestration                                   │ │ │
│  │  │  • Result Aggregation                                    │ │ │
│  │  └──────────────────────────────────────────────────────────┘ │ │
│  └────┬──────────────┬──────────────┬──────────────┬─────────────┘ │
│       │              │              │              │                │
│       ▼              ▼              ▼              ▼                │
│  ┌─────────┐   ┌─────────┐   ┌──────────┐   ┌──────────┐         │
│  │Embedding│   │ Vector  │   │   LLM    │   │  Parser  │         │
│  │Service  │   │  Store  │   │ Service  │   │ Factory  │         │
│  └────┬────┘   └────┬────┘   └────┬─────┘   └────┬─────┘         │
│       │             │             │              │                 │
└───────┼─────────────┼─────────────┼──────────────┼─────────────────┘
        │             │             │              │
        ▼             ▼             ▼              ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    INTEGRATION LAYER                                 │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐             │
│  │   OpenAI     │  │    FAISS     │  │  Tesseract   │             │
│  │   API        │  │  Vector DB   │  │     OCR      │             │
│  └──────────────┘  └──────────────┘  └──────────────┘             │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
        │                     │                    │
        ▼                     ▼                    ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      PARSER LAYER                                    │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐ │
│  │   PDF   │  │  DOCX   │  │  Image  │  │   CSV   │  │   DB    │ │
│  │ Parser  │  │ Parser  │  │ Parser  │  │ Parser  │  │ Parser  │ │
│  └────┬────┘  └────┬────┘  └────┬────┘  └────┬────┘  └────┬────┘ │
│       │            │            │            │            │         │
└───────┼────────────┼────────────┼────────────┼────────────┼─────────┘
        │            │            │            │            │
        ▼            ▼            ▼            ▼            ▼
┌─────────────────────────────────────────────────────────────────────┐
│                        DATA LAYER                                    │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐             │
│  │   Uploads    │  │  Vector DB   │  │   Metadata   │             │
│  │ /data/uploads│  │ /data/faiss  │  │metadata.json │             │
│  └──────────────┘  └──────────────┘  └──────────────┘             │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘


═══════════════════════════════════════════════════════════════════════
                          DATA FLOW
═══════════════════════════════════════════════════════════════════════

UPLOAD FLOW:
━━━━━━━━━━━━

1. Client uploads file → POST /upload
2. File saved to disk → /data/uploads/
3. Parser selected → ParserFactory
4. Document parsed → Text + Metadata extracted
5. Text chunked → TextChunker (with overlap)
6. Embeddings generated → EmbeddingService (OpenAI/Local)
7. Vectors stored → VectorStore (FAISS)
8. Metadata saved → metadata.json
9. Response returned → file_id, chunks_count, etc.


QUERY FLOW:
━━━━━━━━━━━

1. Client sends question → POST /query
2. Optional: Image OCR → ImageParser (Tesseract)
3. Query embedded → EmbeddingService
4. Similarity search → VectorStore.search()
5. Top-K chunks retrieved → with metadata
6. Context constructed → Format chunks + sources
7. Prompt built → System + Context + Question
8. LLM generates answer → OpenAI API
9. Response formatted → Answer + Context + Metadata
10. Response returned → Client


═══════════════════════════════════════════════════════════════════════
                          KEY COMPONENTS
═══════════════════════════════════════════════════════════════════════

┌─────────────────────────────────────────────────────────────────┐
│ RAGService (Core Orchestrator)                                  │
├─────────────────────────────────────────────────────────────────┤
│ • process_document(): Parse → Chunk → Embed → Store            │
│ • query(): Embed → Search → Retrieve → Generate                │
│ • delete_document(): Remove from vector store                  │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│ ParserFactory (Document Processing)                             │
├─────────────────────────────────────────────────────────────────┤
│ • PDFParser: PyMuPDF, pdfplumber, OCR fallback                 │
│ • DocxParser: python-docx, tables, metadata                    │
│ • ImageParser: Tesseract/EasyOCR                               │
│ • CSVParser: pandas, statistics                                │
│ • DatabaseParser: sqlite3, schema extraction                   │
│ • TextParser: Universal text file support                      │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│ EmbeddingService (Vector Generation)                            │
├─────────────────────────────────────────────────────────────────┤
│ • OpenAI: text-embedding-3-small (1536 dim)                    │
│ • Local: SentenceTransformers (384-768 dim)                   │
│ • Batch processing for efficiency                              │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│ VectorStore (Similarity Search)                                 │
├─────────────────────────────────────────────────────────────────┤
│ • FAISS IndexFlatL2 for similarity                             │
│ • Metadata storage with pickle                                 │
│ • File-specific filtering                                      │
│ • Persistent storage                                           │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│ LLMService (Answer Generation)                                  │
├─────────────────────────────────────────────────────────────────┤
│ • OpenAI GPT-4 Turbo                                           │
│ • Context-aware prompting                                      │
│ • Source attribution                                           │
│ • Token management                                             │
└─────────────────────────────────────────────────────────────────┘


═══════════════════════════════════════════════════════════════════════
                      DEPLOYMENT ARCHITECTURE
═══════════════════════════════════════════════════════════════════════

DOCKER COMPOSE:
━━━━━━━━━━━━━━━

┌─────────────────────────────────────────────────────────────────┐
│                      Docker Network (rag-network)                │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌───────────────────────┐      ┌───────────────────────┐      │
│  │    API Container      │      │    UI Container       │      │
│  │   (smart-rag-api)     │      │   (smart-rag-ui)      │      │
│  ├───────────────────────┤      ├───────────────────────┤      │
│  │ • FastAPI app         │      │ • Streamlit app       │      │
│  │ • Port: 8000          │◄─────┤ • Port: 8501          │      │
│  │ • Tesseract OCR       │      │ • API client          │      │
│  │ • All services        │      │                       │      │
│  └────────┬──────────────┘      └───────────────────────┘      │
│           │                                                     │
│           ▼                                                     │
│  ┌─────────────────────────────────────────────────────────┐  │
│  │              Shared Volumes                              │  │
│  ├─────────────────────────────────────────────────────────┤  │
│  │ • ./data:/app/data    (uploads, FAISS index)           │  │
│  │ • ./logs:/app/logs    (application logs)               │  │
│  └─────────────────────────────────────────────────────────┘  │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘


═══════════════════════════════════════════════════════════════════════
                       TECHNOLOGY STACK
═══════════════════════════════════════════════════════════════════════

Backend:        FastAPI, Python 3.11, Async/Await
Vector DB:      FAISS (Facebook AI Similarity Search)
Embeddings:     OpenAI text-embedding-3-small / SentenceTransformers
LLM:            OpenAI GPT-4 Turbo
OCR:            Tesseract / EasyOCR
Parsers:        PyMuPDF, pdfplumber, python-docx, pandas
Frontend:       Streamlit
Container:      Docker, docker-compose
Config:         Pydantic Settings, python-dotenv
Logging:        Python logging module
Validation:     Pydantic models
Testing:        pytest, pytest-asyncio


═══════════════════════════════════════════════════════════════════════
                         SECURITY LAYERS
═══════════════════════════════════════════════════════════════════════

1. Input Validation     → Pydantic models validate all inputs
2. File Size Limits     → Max 50MB (configurable)
3. File Type Validation → Extension checking
4. API Key Security     → Environment variables only
5. CORS Configuration   → Configurable allowed origins
6. Error Handling       → No sensitive info in errors
7. Logging              → Structured, no secrets logged


═══════════════════════════════════════════════════════════════════════
