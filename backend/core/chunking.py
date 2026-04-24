from typing import List
from backend.utils.config import CHUNK_SIZE, CHUNK_OVERLAP


class Chunker:
    def split(self, text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> List[str]:
        words = text.split()
        chunks, start = [], 0
        while start < len(words):
            end = start + chunk_size
            chunks.append(" ".join(words[start:end]))
            start += chunk_size - overlap
        return [c for c in chunks if c.strip()]
