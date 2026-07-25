from __future__ import annotations

from pathlib import Path

import pytest

from src.config import WORKSPACE_ROOT, Settings, ensure_within_workspace


def test_default_runtime_paths_stay_in_workspace():
    settings = Settings.from_env()
    for path in (
        settings.data_dir,
        settings.uploads_dir,
        settings.page_images_dir,
        settings.index_dir,
        settings.model_cache_dir,
        settings.temp_dir,
    ):
        path.resolve().relative_to(WORKSPACE_ROOT.resolve())


def test_outside_workspace_is_rejected():
    outside = Path(WORKSPACE_ROOT.anchor) / "definitely-outside-vlm"
    with pytest.raises(ValueError, match="outside the workspace"):
        ensure_within_workspace(outside)

