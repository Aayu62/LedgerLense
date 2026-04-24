import os
import shutil
from fastapi import APIRouter, UploadFile, File, HTTPException
from backend.core.pipeline import Pipeline
from backend.core.query_engine import QueryEngine
from backend.core.anomaly import AnomalyDetector
from backend.core import storage
from backend.models.document import QueryRequest, QueryResponse
from backend.utils.config import UPLOAD_DIR

router = APIRouter()
pipeline = Pipeline()
query_engine = QueryEngine()
anomaly_detector = AnomalyDetector()


@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, 'wb') as f:
        shutil.copyfileobj(file.file, f)

    try:
        result = pipeline.process_document(file_path, file.filename)
        return {"doc_id": result["doc_id"], "status": "processed",
                "file_name": result["file_name"], "chunks": result["chunks_count"]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/extract/{doc_id}")
async def extract_data(doc_id: str):
    data = storage.load(doc_id)
    if not data:
        raise HTTPException(status_code=404, detail="Document not found")
    return {k: v for k, v in data.items() if k != 'raw_text'}


@router.post("/query")
async def query_document(request: QueryRequest) -> QueryResponse:
    if not request.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty")
    return query_engine.answer(request.query, request.doc_id)


@router.post("/analyze/{doc_id}")
async def analyze_document(doc_id: str):
    data = storage.load(doc_id)
    if not data:
        raise HTTPException(status_code=404, detail="Document not found")
    anomalies = anomaly_detector.detect(data)
    return {"doc_id": doc_id, "anomalies": anomalies,
            "status": "clean" if not anomalies else "issues_found"}


@router.get("/documents")
async def list_documents():
    docs = storage.list_all()
    return [{"doc_id": d.get("doc_id"), "file_name": d.get("file_name"),
             "vendor": d.get("vendor"), "total_amount": d.get("total_amount"),
             "invoice_date": d.get("invoice_date")} for d in docs]


@router.delete("/documents/{doc_id}")
async def delete_document(doc_id: str):
    data = storage.load(doc_id)
    if not data:
        raise HTTPException(status_code=404, detail="Document not found")
    storage.delete(doc_id)
    # Clean up FAISS files
    from backend.utils.config import FAISS_DIR
    for ext in ['.index', '.meta.json']:
        path = os.path.join(FAISS_DIR, f"{doc_id}{ext}")
        if os.path.exists(path):
            os.remove(path)
    return {"status": "deleted", "doc_id": doc_id}
