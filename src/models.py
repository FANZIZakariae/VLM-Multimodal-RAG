"""Vision-language adapters for local Ollama and optional Gemini."""

from __future__ import annotations

import base64
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_ollama import ChatOllama

from src.config import Settings, ensure_within_workspace


def _content_to_text(content: Any) -> str:
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):
        parts: list[str] = []
        for block in content:
            if isinstance(block, str):
                parts.append(block)
            elif isinstance(block, dict):
                text = block.get("text")
                if isinstance(text, str):
                    parts.append(text)
        return "\n".join(parts).strip()
    return str(content).strip()


def _image_part(image_bytes: bytes, mime_type: str) -> dict[str, str]:
    encoded = base64.b64encode(image_bytes).decode("ascii")
    return {
        "type": "image_url",
        "image_url": f"data:{mime_type};base64,{encoded}",
    }


@dataclass(frozen=True)
class PromptImage:
    path: Path
    mime_type: str = "image/jpeg"


class GeminiVLM:
    """Small provider boundary used by ingestion and RAG."""

    def __init__(self, settings: Settings):
        self.settings = settings
        api_key = settings.require_api_key()
        self._model = ChatGoogleGenerativeAI(
            model=settings.vlm_model,
            google_api_key=api_key,
            temperature=0,
            max_retries=2,
            timeout=settings.vlm_timeout_seconds,
        )

    def _thinking_control(self) -> str:
        """Disable long hidden reasoning for local Qwen models."""

        model_name = self.settings.vlm_model.lower()
        if self.settings.vlm_provider == "ollama" and "instruct" not in model_name:
            return "/no_think\n"
        return ""

    def health_check(self) -> str:
        response = self._invoke(
            f"{self._thinking_control()}Reply with exactly: MODEL_OK. "
            "Do not add any other text."
        )
        return _content_to_text(response.content)

    def _invoke(self, messages: Any) -> Any:
        return self._model.invoke(messages)

    def describe_image(
        self,
        image_bytes: bytes,
        mime_type: str,
        *,
        source_name: str,
        page_number: int | None = None,
    ) -> str:
        location = f", page {page_number}" if page_number is not None else ""
        prompt = f"""{self._thinking_control()}
Analyze this visual from {source_name}{location} for a retrieval system.

Return a concise but information-dense description containing:
- the main subject and layout;
- all important visible text (OCR);
- tables, chart axes, legends, values, units, and relationships;
- notable objects, labels, warnings, or conclusions.

Do not invent unreadable details. Write plain text, not Markdown tables.
""".strip()
        message = HumanMessage(
            content=[
                {"type": "text", "text": prompt},
                _image_part(image_bytes, mime_type),
            ]
        )
        response = self._invoke([message])
        text = _content_to_text(response.content)
        if not text:
            raise RuntimeError(f"The VLM returned an empty description for {source_name}.")
        return text

    def answer_multimodal(
        self,
        *,
        question: str,
        context: str,
        images: Iterable[PromptImage],
    ) -> str:
        system_message = SystemMessage(
            content=(
                "You are a grounded document assistant. Answer only from the numbered "
                "retrieved context and attached source images. Never use outside facts "
                "to fill a gap. Cite supporting sources using [1], [2], etc. Preserve "
                "names, numbers, units, and qualifiers exactly. If the answer is not "
                "supported, say that the indexed documents do not contain enough "
                "information. Answer in the same language as the question."
            )
        )
        user_parts: list[dict[str, str]] = [
            {
                "type": "text",
                "text": (
                    f"{self._thinking_control()}Question:\n{question}\n\n"
                    f"Retrieved context:\n{context}\n\n"
                    "Provide the final answer immediately. Use no more than 180 words "
                    "and include inline source citations."
                ),
            }
        ]
        for prompt_image in images:
            safe_path = ensure_within_workspace(prompt_image.path)
            user_parts.append(_image_part(safe_path.read_bytes(), prompt_image.mime_type))

        response = self._invoke(
            [system_message, HumanMessage(content=user_parts)]
        )
        text = _content_to_text(response.content)
        if not text and self.settings.vlm_provider == "ollama":
            retry_message = HumanMessage(
                content=(
                    f"{self._thinking_control()}Answer directly in at most 120 words. "
                    f"Do not show analysis or reasoning. "
                    f"Use only this retrieved context.\n\nQuestion:\n{question}\n\n"
                    f"Context:\n{context[:6000]}\n\n"
                    "Include inline citations such as [1]."
                )
            )
            response = self._invoke([system_message, retry_message])
            text = _content_to_text(response.content)
        if not text:
            done_reason = getattr(response, "response_metadata", {}).get(
                "done_reason",
                "unknown",
            )
            raise RuntimeError(
                f"The VLM stopped before producing a final answer "
                f"(reason: {done_reason})."
            )
        return text


class OllamaVLM(GeminiVLM):
    """Local Qwen3-VL adapter using LangChain's ChatOllama integration."""

    def __init__(self, settings: Settings):
        self.settings = settings
        self._model = ChatOllama(
            model=settings.vlm_model,
            base_url=settings.ollama_base_url,
            temperature=0,
            reasoning=False,
            num_ctx=4096,
            num_predict=512,
            keep_alive="10m",
            validate_model_on_init=True,
            sync_client_kwargs={"timeout": settings.vlm_timeout_seconds},
        )

    def _invoke(self, messages: Any) -> Any:
        return self._model.invoke(messages, reasoning=False)


def create_vlm(settings: Settings) -> GeminiVLM | OllamaVLM:
    if settings.vlm_provider == "ollama":
        return OllamaVLM(settings)
    if settings.vlm_provider == "gemini":
        return GeminiVLM(settings)
    raise ValueError(f"Unsupported VLM provider: {settings.vlm_provider}")
