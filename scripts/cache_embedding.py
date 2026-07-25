"""Download the configured embedding model once, then validate offline loading."""

from __future__ import annotations

import sys
from pathlib import Path

import truststore
from sentence_transformers import SentenceTransformer

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import Settings


settings = Settings.from_env()
cache_folder = str(settings.model_cache_dir / "sentence_transformers")

try:
    model = SentenceTransformer(
        settings.embedding_model,
        cache_folder=cache_folder,
        device="cpu",
        local_files_only=True,
    )
    state = "already cached"
except (OSError, ValueError):
    # Preserve TLS verification while including a corporate Windows root CA.
    truststore.inject_into_ssl()
    model = SentenceTransformer(
        settings.embedding_model,
        cache_folder=cache_folder,
        device="cpu",
        local_files_only=False,
    )
    state = "downloaded"

dimension = model.get_embedding_dimension()
print(f"Embedding model {state}: {settings.embedding_model} ({dimension} dimensions)")
