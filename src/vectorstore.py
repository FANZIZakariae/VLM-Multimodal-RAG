"""Text chunking, multilingual embeddings, and safe FAISS persistence."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Iterable

from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from src.config import Settings, ensure_within_workspace


INDEX_FILENAMES = ("index.faiss", "index.pkl", "manifest.json")


def create_embeddings(settings: Settings) -> Embeddings:
    """Create the local multilingual embedding model.

    The environment variables in ``sitecustomize.py`` ensure model weights are
    downloaded only under ``data/model_cache`` in this workspace.
    """
    # Corporate Windows environments commonly install an HTTPS inspection CA
    # in the operating-system trust store. Keep verification enabled while
    # making that store available to Hugging Face/httpx.
    try:
        import truststore

        truststore.inject_into_ssl()
    except (ImportError, RuntimeError):
        pass

    return HuggingFaceEmbeddings(
        model_name=settings.embedding_model,
        model_kwargs={"device": "cpu", "local_files_only": True},
        encode_kwargs={"normalize_embeddings": True},
        cache_folder=str(settings.model_cache_dir / "sentence_transformers"),
    )


def chunk_documents(documents: Iterable[Document], settings: Settings) -> list[Document]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    chunks = splitter.split_documents(list(documents))
    for index, chunk in enumerate(chunks, start=1):
        chunk.metadata["chunk_id"] = index
    return chunks


class VectorStoreManager:
    def __init__(self, settings: Settings, embeddings: Embeddings):
        self.settings = settings
        self.embeddings = embeddings
        self.index_dir = ensure_within_workspace(settings.index_dir)
        self._store: FAISS | None = None

    @property
    def is_ready(self) -> bool:
        return self._store is not None or self.exists_on_disk()

    def exists_on_disk(self) -> bool:
        return (self.index_dir / "index.faiss").is_file() and (
            self.index_dir / "index.pkl"
        ).is_file()

    def rebuild(self, documents: list[Document]) -> int:
        if not documents:
            raise ValueError("Cannot build a FAISS index without documents.")
        self.clear()
        self._store = FAISS.from_documents(documents, self.embeddings)
        self.index_dir.mkdir(parents=True, exist_ok=True)
        self._store.save_local(str(self.index_dir))
        manifest = {
            "created_at": datetime.now(UTC).isoformat(),
            "chunk_count": len(documents),
            "embedding_model": self.settings.embedding_model,
        }
        (self.index_dir / "manifest.json").write_text(
            json.dumps(manifest, indent=2),
            encoding="utf-8",
        )
        return len(documents)

    def load(self) -> bool:
        if not self.exists_on_disk():
            self._store = None
            return False

        # The pickle is accepted only because both the path and writer are
        # controlled by this application and constrained to the workspace.
        self._store = FAISS.load_local(
            str(self.index_dir),
            self.embeddings,
            allow_dangerous_deserialization=True,
        )
        return True

    def search(self, query: str, *, k: int | None = None) -> list[tuple[Document, float]]:
        if self._store is None and not self.load():
            raise ValueError("No FAISS knowledge base is available. Process documents first.")
        if not query.strip():
            raise ValueError("The question cannot be empty.")
        assert self._store is not None
        return self._store.similarity_search_with_score(
            query.strip(),
            k=k or self.settings.retrieval_top_k,
        )

    def search_by_content_types(
        self,
        query: str,
        content_types: set[str],
        *,
        k: int,
    ) -> list[tuple[Document, float]]:
        if self._store is None and not self.load():
            raise ValueError("No FAISS knowledge base is available. Process documents first.")
        assert self._store is not None
        return self._store.similarity_search_with_score(
            query.strip(),
            k=k,
            filter=lambda metadata: metadata.get("content_type") in content_types,
            fetch_k=max(20, k * 5),
        )

    def manifest(self) -> dict[str, object] | None:
        path = ensure_within_workspace(self.index_dir / "manifest.json")
        if not path.is_file():
            return None
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return None

    def clear(self) -> None:
        self._store = None
        for filename in INDEX_FILENAMES:
            path = ensure_within_workspace(self.index_dir / filename)
            if path.is_file():
                path.unlink()
