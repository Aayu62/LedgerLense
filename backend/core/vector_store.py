import os
import json
import numpy as np
import faiss
from typing import List, Dict, Tuple
from backend.utils.config import FAISS_DIR


class VectorStore:
    def __init__(self, doc_id: str):
        self.doc_id = doc_id
        self.index_path = os.path.join(FAISS_DIR, f"{doc_id}.index")
        self.meta_path = os.path.join(FAISS_DIR, f"{doc_id}.meta.json")
        self.index: faiss.Index = None
        self.metadata: List[Dict] = []
        self._load()

    def _load(self):
        if os.path.exists(self.index_path) and os.path.exists(self.meta_path):
            self.index = faiss.read_index(self.index_path)
            with open(self.meta_path, 'r') as f:
                self.metadata = json.load(f)

    def add(self, embeddings: List[List[float]], chunks: List[str]):
        vectors = np.array(embeddings, dtype='float32')
        dim = vectors.shape[1]
        if self.index is None:
            self.index = faiss.IndexFlatL2(dim)
        self.index.add(vectors)
        self.metadata.extend([{"chunk_id": f"{self.doc_id}_{i}", "doc_id": self.doc_id, "text": c}
                               for i, c in enumerate(chunks)])
        faiss.write_index(self.index, self.index_path)
        with open(self.meta_path, 'w') as f:
            json.dump(self.metadata, f)

    def search(self, query_embedding: List[float], k: int = 5) -> List[Dict]:
        if self.index is None or self.index.ntotal == 0:
            return []
        vector = np.array([query_embedding], dtype='float32')
        k = min(k, self.index.ntotal)
        distances, indices = self.index.search(vector, k)
        results = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx < len(self.metadata):
                item = self.metadata[idx].copy()
                item['score'] = float(dist)
                results.append(item)
        return results


class GlobalVectorStore:
    """Search across all indexed documents."""

    def search_all(self, query_embedding: List[float], k: int = 5, doc_id: str = None) -> List[Dict]:
        results = []
        for fname in os.listdir(FAISS_DIR):
            if not fname.endswith('.index'):
                continue
            did = fname.replace('.index', '')
            if doc_id and did != doc_id:
                continue
            store = VectorStore(did)
            results.extend(store.search(query_embedding, k))
        results.sort(key=lambda x: x.get('score', float('inf')))
        return results[:k]
