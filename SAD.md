🏗️ Software Architecture Document (SAD)
🧠 Product: AI Financial Document Intelligence System (RAG-based)
1. 📌 Introduction
1.1 Purpose

This document defines the overall system architecture, including:

components
data flow
interactions
deployment model

It ensures the system is:

scalable
modular
maintainable
1.2 Scope

Covers:

backend services
processing pipelines
LLM integration
storage layers
frontend interaction
2. 🧱 Architectural Style
2.1 Chosen Architecture:
👉 Modular Layered Architecture with Pipeline-Based Processing
2.2 Why this architecture?
Clear separation of concerns
Easy to extend (add OCR, new models)
Supports independent modules
Ideal for ML pipelines
3. 🧩 High-Level Architecture
┌──────────────┐
│   Frontend   │
└──────┬───────┘
       │
       ▼
┌──────────────┐
│  FastAPI     │  ← API Layer
└──────┬───────┘
       │
       ▼
┌──────────────────────────────┐
│  Processing Pipeline Layer   │
│ ─────────────────────────── │
│  Ingestion → Preprocess →   │
│  Extraction → Embedding     │
└──────┬───────────┬──────────┘
       │           │
       ▼           ▼
┌──────────────┐ ┌──────────────┐
│ Vector DB    │ │ Structured DB│
│ (FAISS)      │ │ (SQLite/JSON)│
└──────┬───────┘ └──────┬───────┘
       │                │
       ▼                ▼
     Retrieval       Metadata
       │
       ▼
┌──────────────┐
│ LLM (Ollama) │
└──────────────┘
4. 🧠 Core Components
4.1 Frontend Layer
Responsibilities:
file upload
user query input
display results
Tech:
Streamlit
4.2 API Layer (FastAPI)
Responsibilities:
handle HTTP requests
route requests to services
manage responses
Key Endpoints:
/upload
/extract
/query
/analyze
4.3 Processing Pipeline Layer

This is the heart of the system.

4.3.1 Ingestion Module
Accept file
Extract raw text
4.3.2 Preprocessing Module
clean text
normalize formats
remove noise
4.3.3 Chunking Module
split text into chunks
optimize chunk size
4.3.4 Extraction Module
regex-based extraction
NLP (NER)
LLM fallback
4.3.5 Embedding Module
convert text → vectors
use sentence-transformers
4.3.6 Storage Module
store embeddings
store structured data
5. 🗄️ Data Storage Architecture
5.1 Vector Database (FAISS)
Stores:
document embeddings
chunk metadata
Purpose:
semantic retrieval
5.2 Structured Storage
Options:
SQLite / JSON
Stores:
extracted fields
document metadata
6. 🔍 Retrieval & Query Architecture
Flow:
User query received
Convert query → embedding
Search FAISS (top-k results)
Retrieve relevant chunks
Send to LLM with prompt
Generate answer
Key Concept:
👉 Retrieval-Augmented Generation (RAG)
prevents hallucination
ensures context-based answers
7. 🤖 LLM Integration Layer
Model:
Open-source LLM via Ollama
Responsibilities:
answer generation
structured extraction fallback
reasoning
Interaction:
REST API call to local model
8. ⚠️ Anomaly Detection Module
Responsibilities:
detect inconsistencies
Types:
total mismatch
missing fields
duplicates
Approach:
rule-based logic
optional ML (future)
9. 🔄 Data Flow (End-to-End)
9.1 Document Processing Flow
Upload → Extract Text → Clean → Chunk → 
Extract Fields → Generate Embeddings → Store
9.2 Query Flow
User Query → Embedding → Retrieval →
LLM → Answer → Response
9.3 Anomaly Flow
Structured Data → Validation Rules → Alerts
10. ⚙️ Deployment Architecture
10.1 Local Deployment (Primary)
Backend + LLM run locally
No external APIs
10.2 Optional Cloud Deployment
Backend: Render / Railway
Frontend: Streamlit Cloud
LLM: local or lightweight hosted
11. 🔐 Security Considerations
local processing (data privacy)
no external API calls
file validation before processing
12. ⚡ Performance Considerations
optimize chunk size
limit top-k retrieval
cache embeddings
batch processing
13. 📈 Scalability Strategy
modular services
pluggable vector DB
replace LLM easily
add async processing
14. 🧪 Error Handling
fallback to LLM if extraction fails
return “Not Found” instead of hallucination
log errors for debugging
15. 🔮 Future Architecture Enhancements
microservices architecture
distributed vector DB
GPU acceleration
real-time streaming
✅ Final Summary

This architecture ensures:

modularity → easy to extend
scalability → supports growth
robustness → handles real-world variability
cost efficiency → fully open-source