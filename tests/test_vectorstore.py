from __future__ import annotations

import math

from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings

from src.vectorstore import VectorStoreManager, chunk_documents


class KeywordEmbeddings(Embeddings):
    keywords = ("cardiology", "radiology", "vision", "retrieval")

    def _vector(self, text: str) -> list[float]:
        lowered = text.lower()
        values = [float(lowered.count(keyword)) for keyword in self.keywords]
        if not any(values):
            values = [0.1, 0.1, 0.1, 0.1]
        norm = math.sqrt(sum(value * value for value in values))
        return [value / norm for value in values]

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self._vector(text) for text in texts]

    def embed_query(self, text: str) -> list[float]:
        return self._vector(text)


def test_chunk_build_search_reload_and_clear(test_settings):
    documents = [
        Document(
            page_content="Cardiology cardiology imaging findings.",
            metadata={"filename": "heart.txt", "content_type": "text"},
        ),
        Document(
            page_content="Vision retrieval for radiology images.",
            metadata={"filename": "vision.txt", "content_type": "text"},
        ),
    ]
    chunks = chunk_documents(documents, test_settings)
    manager = VectorStoreManager(test_settings, KeywordEmbeddings())

    assert manager.rebuild(chunks) == 2
    assert manager.exists_on_disk()
    results = manager.search("cardiology", k=1)
    assert results[0][0].metadata["filename"] == "heart.txt"

    reloaded = VectorStoreManager(test_settings, KeywordEmbeddings())
    assert reloaded.load()
    assert reloaded.search("vision retrieval", k=1)[0][0].metadata["filename"] == "vision.txt"

    reloaded.clear()
    assert not reloaded.exists_on_disk()

