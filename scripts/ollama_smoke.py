"""Live two-step smoke test for local Qwen3-VL + FAISS RAG."""

from __future__ import annotations

import argparse
import sys
from dataclasses import replace
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import Settings
from src.ingestion import DocumentIngestor
from src.models import create_vlm
from src.rag import MultimodalRAG
from src.vectorstore import VectorStoreManager, chunk_documents, create_embeddings


def smoke_settings() -> Settings:
    base = Settings.from_env()
    runtime = base.temp_dir / "ollama_smoke"
    settings = replace(
        base,
        vlm_provider="ollama",
        vlm_model=base.ollama_model,
        data_dir=runtime,
        uploads_dir=runtime / "uploads",
        page_images_dir=runtime / "page_images",
        index_dir=runtime / "faiss_index",
        retrieval_top_k=2,
        max_prompt_images=1,
    )
    settings.ensure_directories()
    return settings


def build_index() -> None:
    settings = smoke_settings()
    source = PROJECT_ROOT / "samples" / "sample_chart.png"
    vision = create_vlm(settings)
    ingestor = DocumentIngestor(
        settings,
        vision,
        on_progress=lambda message: print(f"PROGRESS {message}", flush=True),
    )
    result = ingestor.ingest(source.name, source.read_bytes())
    chunks = chunk_documents(result.documents, settings)
    manager = VectorStoreManager(settings, create_embeddings(settings))
    count = manager.rebuild(chunks)
    print(f"OLLAMA_SMOKE_INDEX_OK chunks={count} visual_calls={result.visual_calls}")


def query_index() -> None:
    settings = smoke_settings()
    manager = VectorStoreManager(settings, create_embeddings(settings))
    if not manager.load():
        raise RuntimeError("Smoke index is missing. Run the 'index' mode first.")
    rag = MultimodalRAG(settings, manager, create_vlm(settings))
    result = rag.answer(
        "What were the Q1, Q2, and Q3 results, and by how much did Q3 exceed the target?"
    )
    print("OLLAMA_SMOKE_ANSWER")
    print(result.answer)
    print("OLLAMA_SMOKE_SOURCES")
    for source in result.sources:
        print(f"{source.label} image_used={source.image_used}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("index", "query"))
    arguments = parser.parse_args()
    if arguments.mode == "index":
        build_index()
    else:
        query_index()

