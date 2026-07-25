"""Application configuration and workspace path safety."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

import sitecustomize  # noqa: F401  # Apply workspace-local cache routing.
from dotenv import load_dotenv


WORKSPACE_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(WORKSPACE_ROOT / ".env")


def _read_positive_int(name: str, default: int, *, allow_zero: bool = False) -> int:
    raw_value = os.getenv(name, str(default))
    try:
        value = int(raw_value)
    except ValueError as exc:
        raise ValueError(f"{name} must be an integer, received {raw_value!r}.") from exc

    minimum = 0 if allow_zero else 1
    if value < minimum:
        raise ValueError(f"{name} must be at least {minimum}, received {value}.")
    return value


def ensure_within_workspace(path: Path) -> Path:
    """Resolve a path and reject anything outside the project workspace."""

    resolved = path.resolve()
    try:
        resolved.relative_to(WORKSPACE_ROOT.resolve())
    except ValueError as exc:
        raise ValueError(f"Refusing to access a path outside the workspace: {resolved}") from exc
    return resolved


@dataclass(frozen=True)
class Settings:
    workspace_root: Path
    data_dir: Path
    uploads_dir: Path
    page_images_dir: Path
    index_dir: Path
    model_cache_dir: Path
    temp_dir: Path
    google_api_key: str | None
    vlm_provider: str
    vlm_model: str
    ollama_model: str
    gemini_model: str
    ollama_base_url: str
    embedding_model: str
    chunk_size: int
    chunk_overlap: int
    retrieval_top_k: int
    max_visual_pages: int
    max_prompt_images: int
    vlm_timeout_seconds: int

    @classmethod
    def from_env(cls) -> "Settings":
        data_dir = ensure_within_workspace(WORKSPACE_ROOT / "data")
        chunk_size = _read_positive_int("CHUNK_SIZE", 800)
        chunk_overlap = _read_positive_int("CHUNK_OVERLAP", 120, allow_zero=True)
        if chunk_overlap >= chunk_size:
            raise ValueError("CHUNK_OVERLAP must be smaller than CHUNK_SIZE.")

        provider = os.getenv("VLM_PROVIDER", "ollama").strip().lower()
        if provider not in {"ollama", "gemini"}:
            raise ValueError(
                f"Unsupported VLM_PROVIDER {provider!r}. Use 'ollama' or 'gemini'."
            )
        ollama_model = os.getenv("OLLAMA_MODEL", "qwen3-vl:2b-instruct").strip()
        gemini_model = os.getenv(
            "GEMINI_MODEL",
            os.getenv("VLM_MODEL", "gemini-3.5-flash-lite"),
        ).strip()
        model_name = ollama_model if provider == "ollama" else gemini_model

        settings = cls(
            workspace_root=WORKSPACE_ROOT.resolve(),
            data_dir=data_dir,
            uploads_dir=ensure_within_workspace(data_dir / "uploads"),
            page_images_dir=ensure_within_workspace(data_dir / "page_images"),
            index_dir=ensure_within_workspace(data_dir / "faiss_index"),
            model_cache_dir=ensure_within_workspace(data_dir / "model_cache"),
            temp_dir=ensure_within_workspace(data_dir / "tmp"),
            google_api_key=os.getenv("GOOGLE_API_KEY") or None,
            vlm_provider=provider,
            vlm_model=model_name,
            ollama_model=ollama_model,
            gemini_model=gemini_model,
            ollama_base_url=os.getenv(
                "OLLAMA_BASE_URL",
                "http://127.0.0.1:11434",
            ).rstrip("/"),
            embedding_model=os.getenv(
                "EMBEDDING_MODEL",
                "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
            ).strip(),
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            retrieval_top_k=_read_positive_int("RETRIEVAL_TOP_K", 4),
            max_visual_pages=_read_positive_int("MAX_VISUAL_PAGES", 3),
            max_prompt_images=_read_positive_int("MAX_PROMPT_IMAGES", 2),
            vlm_timeout_seconds=_read_positive_int("VLM_TIMEOUT_SECONDS", 90),
        )
        settings.ensure_directories()
        return settings

    def ensure_directories(self) -> None:
        for directory in (
            self.data_dir,
            self.uploads_dir,
            self.page_images_dir,
            self.index_dir,
            self.model_cache_dir,
            self.temp_dir,
        ):
            ensure_within_workspace(directory).mkdir(parents=True, exist_ok=True)

    def require_api_key(self) -> str:
        if not self.google_api_key:
            raise ValueError(
                "GOOGLE_API_KEY is missing. Copy .env.example to .env and add a "
                "Gemini API key before processing visual content."
            )
        return self.google_api_key

    def relative_runtime_path(self, path: Path) -> str:
        safe_path = ensure_within_workspace(path)
        return safe_path.relative_to(self.workspace_root).as_posix()

    def resolve_runtime_path(self, relative_path: str) -> Path:
        return ensure_within_workspace(self.workspace_root / relative_path)
