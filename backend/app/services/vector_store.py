from __future__ import annotations

import logging
from typing import List, Tuple

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.config import get_settings
from app.services.mistral_client import mistral_service
from app.utils.chunking import Chunk

logger = logging.getLogger("repo_insight.vector_store")


class RepoVectorStore:
    """
    Holds embeddings (or a TF-IDF fallback) for one repository's indexed
    chunks, and answers similarity search queries used by the QA agent.
    """

    def __init__(self, chunks: List[Chunk]):
        self.chunks = chunks
        self._embeddings: np.ndarray | None = None
        self._tfidf_vectorizer: TfidfVectorizer | None = None
        self._tfidf_matrix = None
        self._mode = "none"

    async def build(self) -> None:
        if not self.chunks:
            self._mode = "none"
            return

        settings = get_settings()
        if settings.mistral_configured:
            try:
                await self._build_with_embeddings()
                self._mode = "embeddings"
                return
            except Exception:  # pragma: no cover - network/key issues
                logger.exception("Falling back to TF-IDF: embedding build failed")

        self._build_with_tfidf()
        self._mode = "tfidf"

    async def _build_with_embeddings(self) -> None:
        texts = [c.text for c in self.chunks]
        batch_size = 64
        vectors: List[List[float]] = []
        for i in range(0, len(texts), batch_size):
            batch = texts[i : i + batch_size]
            vectors.extend(await mistral_service.embed(batch))
        self._embeddings = np.array(vectors)

    def _build_with_tfidf(self) -> None:
        texts = [c.text for c in self.chunks]
        self._tfidf_vectorizer = TfidfVectorizer(max_features=20000, stop_words="english")
        self._tfidf_matrix = self._tfidf_vectorizer.fit_transform(texts)

    async def search(self, query: str, k: int = 6) -> List[Tuple[Chunk, float]]:
        if not self.chunks:
            return []

        if self._mode == "embeddings" and self._embeddings is not None:
            try:
                q_vec = np.array((await mistral_service.embed([query]))[0]).reshape(1, -1)
                sims = cosine_similarity(q_vec, self._embeddings)[0]
            except Exception:
                logger.exception("Embedding query failed, falling back to keyword match")
                return self._keyword_fallback(query, k)
        elif self._mode == "tfidf" and self._tfidf_vectorizer is not None:
            q_vec = self._tfidf_vectorizer.transform([query])
            sims = cosine_similarity(q_vec, self._tfidf_matrix)[0]
        else:
            return self._keyword_fallback(query, k)

        top_idx = np.argsort(sims)[::-1][:k]
        return [(self.chunks[i], float(sims[i])) for i in top_idx if sims[i] > 0]

    def _keyword_fallback(self, query: str, k: int) -> List[Tuple[Chunk, float]]:
        terms = [t.lower() for t in query.split() if len(t) > 2]
        scored = []
        for c in self.chunks:
            text_lower = c.text.lower()
            score = sum(text_lower.count(t) for t in terms)
            if score > 0:
                scored.append((c, float(score)))
        scored.sort(key=lambda x: -x[1])
        return scored[:k]
