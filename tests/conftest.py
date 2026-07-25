from __future__ import annotations

from dataclasses import replace

import pytest

from src.config import Settings


@pytest.fixture
def test_settings(tmp_path):
    base = Settings.from_env()
    data_dir = tmp_path / "runtime"
    settings = replace(
        base,
        data_dir=data_dir,
        uploads_dir=data_dir / "uploads",
        page_images_dir=data_dir / "page_images",
        index_dir=data_dir / "faiss_index",
        model_cache_dir=data_dir / "model_cache",
        temp_dir=data_dir / "tmp",
        google_api_key="test-key",
        chunk_size=120,
        chunk_overlap=20,
        retrieval_top_k=2,
        max_visual_pages=1,
        max_prompt_images=1,
    )
    settings.ensure_directories()
    return settings

