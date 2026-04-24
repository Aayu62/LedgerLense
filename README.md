# 🔍 LedgerLense

AI Financial Document Intelligence System — RAG-based, 100% open-source, locally deployable.

## Features
- PDF ingestion & text extraction
- Hybrid field extraction (regex → NER → LLM fallback)
- Semantic search via FAISS + sentence-transformers
- RAG-based natural language Q&A (Ollama LLM)
- Rule-based anomaly detection
- Streamlit UI with chat interface

## Stack
| Layer | Tech |
|---|---|
| Frontend | Streamlit |
| API | FastAPI |
| PDF | pdfplumber + PyMuPDF |
| NER | spaCy |
| Embeddings | sentence-transformers |
| Vector DB | FAISS |
| LLM | Ollama (local) |

## Setup

### 1. Install dependencies
```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

### 2. Install & start Ollama
```bash
# Install from https://ollama.com
ollama pull llama3
ollama serve
```

### 3. Start the backend
```bash
uvicorn backend.main:app --reload --port 8000
```

### 4. Start the frontend
```bash
streamlit run frontend/app.py
```

Open http://localhost:8501

## API Endpoints
| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/upload` | Upload PDF |
| POST | `/api/v1/extract/{doc_id}` | Get extracted fields |
| POST | `/api/v1/query` | RAG query |
| POST | `/api/v1/analyze/{doc_id}` | Anomaly detection |
| GET | `/api/v1/documents` | List all documents |
| DELETE | `/api/v1/documents/{doc_id}` | Delete document |

API docs: http://localhost:8000/docs

## Configuration
Edit `.env` to change model, chunk size, paths, etc.

## Tests
```bash
pytest tests/
```

## Project Structure
```
LedgerLense/
├── backend/
│   ├── api/routes.py          # FastAPI endpoints
│   ├── core/
│   │   ├── ingestion.py       # PDF → text
│   │   ├── preprocessing.py   # Clean & normalize
│   │   ├── chunking.py        # Split into chunks
│   │   ├── extraction.py      # Hybrid field extractor
│   │   ├── embedding.py       # sentence-transformers
│   │   ├── vector_store.py    # FAISS index
│   │   ├── storage.py         # JSON structured storage
│   │   ├── llm.py             # Ollama client
│   │   ├── retrieval.py       # Retriever
│   │   ├── query_engine.py    # RAG engine
│   │   ├── anomaly.py         # Anomaly detection
│   │   └── pipeline.py        # Orchestrator
│   ├── models/document.py     # Pydantic schemas
│   ├── utils/config.py        # Config from .env
│   └── main.py                # FastAPI app
├── frontend/app.py            # Streamlit UI
├── data/                      # Runtime data (gitignored)
├── tests/test_core.py
├── .env
└── requirements.txt
```
