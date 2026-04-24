from typing import List, Dict, Optional
from backend.core.embedding import EmbeddingService
from backend.core.vector_store import GlobalVectorStore
from backend.utils.config import TOP_K


class Retriever:
    def __init__(self):
        self.embedding_service = EmbeddingService()
        self.vector_store = GlobalVectorStore()

    def retrieve(self, query: str, k: int = TOP_K, doc_id: Optional[str] = None) -> List[Dict]:
        query_embedding = self.embedding_service.embed([query])[0]
        return self.vector_store.search_all(query_embedding, k, doc_id)
