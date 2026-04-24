🧠 Technical Design Document (TDD)
📄 AI Financial Document Intelligence System (RAG-based, Open-Source)
1. 📌 Overview

This document provides:

class-level design
API definitions
data schemas
pseudo-code for core modules

Goal: Enable clean, modular, production-style implementation

2. 🧱 System Modules (Recap)
Ingestion → Preprocessing → Extraction → Embedding → Storage → Retrieval → LLM → Anomaly Detection
3. 🧩 Class-Level Design
3.1 Document Model
class Document:
    def __init__(self, doc_id, file_name, raw_text):
        self.doc_id = doc_id
        self.file_name = file_name
        self.raw_text = raw_text
        self.cleaned_text = None
        self.chunks = []
        self.metadata = {}
3.2 Preprocessor
class Preprocessor:
    def clean_text(self, text: str) -> str:
        # remove noise, normalize text
        pass
3.3 Chunker
class Chunker:
    def split(self, text: str, chunk_size=500, overlap=50) -> list:
        # return list of chunks
        pass
3.4 Extractor (Hybrid)
class Extractor:
    def extract(self, text: str) -> dict:
        data = {}
        data.update(self.regex_extract(text))
        data.update(self.ner_extract(text))
        
        if self.is_incomplete(data):
            data.update(self.llm_extract(text))
        
        return data
3.5 Embedding Service
class EmbeddingService:
    def embed(self, texts: list) -> list:
        # return vector embeddings
        pass
3.6 Vector Store (FAISS)
class VectorStore:
    def __init__(self):
        self.index = None

    def add(self, embeddings, metadata):
        pass

    def search(self, query_embedding, k=5):
        pass
3.7 Retriever
class Retriever:
    def __init__(self, vector_store):
        self.vector_store = vector_store

    def retrieve(self, query: str):
        embedding = EmbeddingService().embed([query])[0]
        return self.vector_store.search(embedding)
3.8 LLM Service (Ollama)
class LLMService:
    def generate(self, prompt: str) -> str:
        # call local LLM API
        pass
3.9 Query Engine (RAG)
class QueryEngine:
    def __init__(self, retriever, llm):
        self.retriever = retriever
        self.llm = llm

    def answer(self, query: str):
        chunks = self.retriever.retrieve(query)
        prompt = self.build_prompt(query, chunks)
        return self.llm.generate(prompt)
3.10 Anomaly Detector
class AnomalyDetector:
    def detect(self, data: dict) -> list:
        anomalies = []

        if self.total_mismatch(data):
            anomalies.append("Total mismatch")

        if self.missing_fields(data):
            anomalies.append("Missing fields")

        return anomalies
4. 🌐 API Design (FastAPI)
4.1 Upload Document
Endpoint:
POST /upload
Request:
file: PDF
Response:
{
  "doc_id": "123",
  "status": "uploaded"
}
4.2 Extract Data
Endpoint:
POST /extract/{doc_id}
Response:
{
  "vendor": "ABC Pvt Ltd",
  "total_amount": 12500,
  "invoice_date": "2026-04-10"
}
4.3 Query Document
Endpoint:
POST /query
Request:
{
  "query": "What is the due date?",
  "doc_id": "123"
}
Response:
{
  "answer": "The due date is May 10, 2026",
  "sources": ["chunk text..."]
}
4.4 Analyze Document (Anomalies)
Endpoint:
POST /analyze/{doc_id}
Response:
{
  "anomalies": [
    "Total mismatch detected"
  ]
}
5. 🗄️ Data Schemas
5.1 Structured Data Schema
{
  "doc_id": "string",
  "vendor": "string",
  "invoice_date": "date",
  "due_date": "date",
  "total_amount": "float",
  "currency": "string"
}
5.2 Chunk Schema
{
  "chunk_id": "string",
  "doc_id": "string",
  "text": "string",
  "embedding": [0.123, 0.456, ...]
}
5.3 Query Response Schema
{
  "query": "string",
  "answer": "string",
  "sources": ["string"],
  "confidence": "float"
}
6. ⚙️ Core Workflows (Pseudo-Code)
6.1 Document Processing Pipeline
def process_document(file):
    text = extract_text(file)

    doc = Document(id, file.name, text)

    doc.cleaned_text = Preprocessor().clean_text(text)

    doc.chunks = Chunker().split(doc.cleaned_text)

    structured_data = Extractor().extract(doc.cleaned_text)

    embeddings = EmbeddingService().embed(doc.chunks)

    VectorStore().add(embeddings, doc.chunks)

    save_structured_data(structured_data)

    return doc.doc_id
6.2 Query Flow (RAG)
def handle_query(query, doc_id):
    chunks = Retriever(vector_store).retrieve(query)

    prompt = f"""
    Answer based only on context.
    Context: {chunks}
    Question: {query}
    """

    answer = LLMService().generate(prompt)

    return answer
6.3 Anomaly Detection
def analyze(doc_id):
    data = load_structured_data(doc_id)

    anomalies = AnomalyDetector().detect(data)

    return anomalies
7. 🔁 Sequence Flow (End-to-End)
Upload → Process
User → API → Ingestion → Preprocessing → Extraction → Embedding → Storage
Query Flow
User → API → Retriever → LLM → Response
8. ⚡ Performance Optimizations
cache embeddings
reuse vector index
limit chunk size
top-k retrieval (k=3–5)
9. 🔐 Error Handling Strategy
fallback to LLM if extraction fails
return safe responses (“Not found”)
log failures
10. 🧪 Testing Strategy
unit tests for each module
integration tests for pipeline
sample document validation
✅ Final Summary

This design ensures:

modular implementation
clear responsibilities
easy debugging
production-like structure