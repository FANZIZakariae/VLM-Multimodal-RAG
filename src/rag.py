"""Grounded multimodal retrieval and answer generation."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from src.config import Settings
from src.models import PromptImage
from src.vectorstore import VectorStoreManager


class AnsweringVLM(Protocol):
    def answer_multimodal(
        self,
        *,
        question: str,
        context: str,
        images: list[PromptImage],
    ) -> str: ...


@dataclass(frozen=True)
class AnswerSource:
    citation: int
    filename: str
    page: int | None
    content_type: str
    snippet: str
    distance: float
    image_used: bool

    @property
    def label(self) -> str:
        page_suffix = f", page {self.page}" if self.page is not None else ""
        return f"[{self.citation}] {self.filename}{page_suffix}"


@dataclass(frozen=True)
class RAGAnswer:
    answer: str
    sources: list[AnswerSource]


def _shorten(text: str, limit: int = 420) -> str:
    compact = " ".join(text.split())
    if len(compact) <= limit:
        return compact
    return compact[: limit - 1].rstrip() + "…"


def _is_generic_image_request(question: str) -> bool:
    lowered = question.lower()
    image_terms = (
        "image",
        "picture",
        "photo",
        "photograph",
        "illustration",
        "l'image",
        "photo",
        "illustration",
    )
    description_terms = (
        "describe",
        "what is in",
        "what's in",
        "show",
        "tell me about",
        "décri",
        "qu'est-ce",
        "que contient",
    )
    return any(term in lowered for term in image_terms) and any(
        term in lowered for term in description_terms
    )


def format_retrieved_context(
    retrieved: list[tuple[object, float]],
) -> tuple[str, list[dict[str, object]]]:
    blocks: list[str] = []
    normalized: list[dict[str, object]] = []
    for citation, (document, distance) in enumerate(retrieved, start=1):
        metadata = getattr(document, "metadata", {})
        page_content = str(getattr(document, "page_content", ""))
        filename = str(metadata.get("filename") or metadata.get("source") or "unknown")
        page = metadata.get("page")
        page_label = f", page {page}" if page is not None else ""
        blocks.append(
            f"[{citation}] Source: {filename}{page_label}\n"
            f"Content:\n{page_content}"
        )
        normalized.append(
            {
                "citation": citation,
                "filename": filename,
                "page": page if isinstance(page, int) else None,
                "content_type": str(metadata.get("content_type", "document")),
                "image_path": metadata.get("image_path"),
                "has_visual_analysis": "Visual analysis:" in page_content,
                "snippet": _shorten(page_content),
                "distance": float(distance),
            }
        )
    return "\n\n---\n\n".join(blocks), normalized


class MultimodalRAG:
    def __init__(
        self,
        settings: Settings,
        vectorstore: VectorStoreManager,
        vision: AnsweringVLM,
    ):
        self.settings = settings
        self.vectorstore = vectorstore
        self.vision = vision

    def answer(self, question: str) -> RAGAnswer:
        clean_question = question.strip()
        if not clean_question:
            raise ValueError("The question cannot be empty.")

        retrieved = self.vectorstore.search(
            clean_question,
            k=self.settings.retrieval_top_k,
        )
        if _is_generic_image_request(clean_question):
            image_results = self.vectorstore.search_by_content_types(
                clean_question,
                {"image"},
                k=min(2, self.settings.retrieval_top_k),
            )
            if image_results:
                retrieved = image_results
        context, source_data = format_retrieved_context(retrieved)
        if not source_data:
            return RAGAnswer(
                answer="The indexed documents do not contain enough information.",
                sources=[],
            )

        prompt_images: list[PromptImage] = []
        used_paths: set[Path] = set()
        for source in source_data:
            if (
                source.get("content_type") != "image"
                and not source.get("has_visual_analysis")
            ):
                continue
            raw_path = source.get("image_path")
            if not isinstance(raw_path, str) or not raw_path:
                continue
            path = self.settings.resolve_runtime_path(raw_path)
            if path in used_paths or not path.is_file():
                continue
            prompt_images.append(PromptImage(path=path))
            used_paths.add(path)
            if len(prompt_images) >= self.settings.max_prompt_images:
                break

        answer = self.vision.answer_multimodal(
            question=clean_question,
            context=context,
            images=prompt_images,
        )
        sources = [
            AnswerSource(
                citation=int(source["citation"]),
                filename=str(source["filename"]),
                page=source["page"] if isinstance(source["page"], int) else None,
                content_type=str(source["content_type"]),
                snippet=str(source["snippet"]),
                distance=float(source["distance"]),
                image_used=(
                    isinstance(source.get("image_path"), str)
                    and self.settings.resolve_runtime_path(str(source["image_path"]))
                    in used_paths
                ),
            )
            for source in source_data
        ]
        return RAGAnswer(answer=answer, sources=sources)
