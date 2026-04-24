from typing import List
from sentence_transformers import SentenceTransformer
from backend.utils.config import EMBEDDING_MODEL

_model = None


def _get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        _model = SentenceTransformer(EMBEDDING_MODEL)
    return _model


class EmbeddingService:
    def embed(self, texts: List[str]) -> List[List[float]]:
        model = _get_model()
        return model.encode(texts, convert_to_numpy=True).tolist()
