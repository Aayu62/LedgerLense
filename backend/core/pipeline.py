import uuid
from typing import Dict
from backend.core.ingestion import extract_text
from backend.core.preprocessing import Preprocessor
from backend.core.chunking import Chunker
from backend.core.extraction import Extractor
from backend.core.embedding import EmbeddingService
from backend.core.vector_store import VectorStore
from backend.core.llm import LLMService
from backend.core import storage


class Pipeline:
    def __init__(self):
        self.preprocessor = Preprocessor()
        self.chunker = Chunker()
        self.llm = LLMService()
        self.extractor = Extractor(llm_service=self.llm)
        self.embedding_service = EmbeddingService()

    def process_document(self, file_path: str, file_name: str) -> Dict:
        doc_id = str(uuid.uuid4())

        # 1. Ingestion
        raw_text = extract_text(file_path)
        if not raw_text:
            raise ValueError("Failed to extract text from document")

        # 2. Preprocessing
        cleaned_text = self.preprocessor.clean_text(raw_text)

        # 3. Chunking
        chunks = self.chunker.split(cleaned_text)

        # 4. Extraction
        structured_data = self.extractor.extract(cleaned_text)
        structured_data['doc_id'] = doc_id
        structured_data['file_name'] = file_name
        structured_data['raw_text'] = raw_text

        # 5. Embedding
        embeddings = self.embedding_service.embed(chunks)

        # 6. Storage
        vector_store = VectorStore(doc_id)
        vector_store.add(embeddings, chunks)
        storage.save(doc_id, structured_data)

        return {
            "doc_id": doc_id,
            "file_name": file_name,
            "chunks_count": len(chunks),
            "structured_data": structured_data
        }
