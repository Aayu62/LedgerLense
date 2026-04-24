from typing import List, Dict, Optional
from pydantic import BaseModel

class Document(BaseModel):
    doc_id: str
    file_name: str
    raw_text: str
    cleaned_text: Optional[str] = None
    chunks: List[str] = []
    metadata: Dict = {}

class StructuredData(BaseModel):
    doc_id: str
    vendor: Optional[str] = None
    invoice_date: Optional[str] = None
    due_date: Optional[str] = None
    total_amount: Optional[float] = None
    currency: Optional[str] = None

class QueryRequest(BaseModel):
    query: str
    doc_id: Optional[str] = None

class QueryResponse(BaseModel):
    query: str
    answer: str
    sources: List[str]
    confidence: float = 0.0
