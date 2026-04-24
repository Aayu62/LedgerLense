from typing import Optional, Dict
from backend.core.retrieval import Retriever
from backend.core.llm import LLMService
from backend.models.document import QueryResponse


class QueryEngine:
    def __init__(self):
        self.retriever = Retriever()
        self.llm = LLMService()

    def answer(self, query: str, doc_id: Optional[str] = None) -> QueryResponse:
        chunks = self.retriever.retrieve(query, doc_id=doc_id)

        if not chunks:
            return QueryResponse(
                query=query,
                answer="Information not available in the uploaded documents.",
                sources=[],
                confidence=0.0
            )

        context = "\n\n".join(c['text'] for c in chunks)
        sources = [c['text'][:300] for c in chunks]

        prompt = f"""You are a financial document assistant. Answer ONLY based on the context below.
If the answer is not in the context, say "Information not available."

Context:
{context}

Question: {query}

Answer:"""

        answer = self.llm.generate(prompt)

        # Confidence: inverse of average L2 distance (lower distance = higher confidence)
        avg_score = sum(c.get('score', 1.0) for c in chunks) / len(chunks)
        confidence = round(max(0.0, min(1.0, 1.0 / (1.0 + avg_score))), 2)

        return QueryResponse(query=query, answer=answer, sources=sources, confidence=confidence)
