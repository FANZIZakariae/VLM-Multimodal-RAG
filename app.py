"""Streamlit interface for the multimodal RAG MVP."""

from __future__ import annotations

import time
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeoutError
import json
from dataclasses import replace

import streamlit as st

from src.config import Settings, ensure_within_workspace
from src.ingestion import DocumentIngestor, IngestionError
from src.models import create_vlm
from src.rag import MultimodalRAG, RAGAnswer
from src.ui import (
    inject_immersive_ui,
    render_architecture_diagram,
    render_console_label,
    render_hero,
    render_index_readout,
    render_launch_rail,
    render_model_readout,
    render_processing_stage,
    render_sidebar_brand,
    render_sidebar_section,
    render_source_card,
    render_top_hud,
    render_workspace_header,
)
from src.vectorstore import VectorStoreManager, chunk_documents, create_embeddings


st.set_page_config(
    page_title="Assistant RAG Multimodal",
    page_icon="🔎",
    layout="wide",
)


@st.cache_resource(show_spinner=False)
def cached_embeddings(model_name: str):
    settings = Settings.from_env()
    if settings.embedding_model != model_name:
        settings = replace(settings, embedding_model=model_name)
    return create_embeddings(settings)


def effective_settings(
    base: Settings,
    provider: str,
    session_api_key: str,
) -> Settings:
    api_key = base.google_api_key or session_api_key.strip() or None
    model = base.ollama_model if provider == "ollama" else base.gemini_model
    return replace(
        base,
        google_api_key=api_key,
        vlm_provider=provider,
        vlm_model=model,
    )


def get_manager(settings: Settings) -> VectorStoreManager:
    manager = st.session_state.get("vector_manager")
    if isinstance(manager, VectorStoreManager):
        return manager
    embeddings = cached_embeddings(settings.embedding_model)
    manager = VectorStoreManager(settings, embeddings)
    manager.load()
    st.session_state.vector_manager = manager
    return manager


def clear_runtime_data(settings: Settings) -> None:
    """Remove only known app runtime files from explicit workspace folders."""

    index_files = ("index.faiss", "index.pkl", "manifest.json")
    for filename in index_files:
        path = ensure_within_workspace(settings.index_dir / filename)
        if path.is_file():
            path.unlink()

    for directory in (settings.uploads_dir, settings.page_images_dir):
        safe_directory = ensure_within_workspace(directory)
        for path in safe_directory.iterdir():
            safe_path = ensure_within_workspace(path)
            if safe_path.is_file() and safe_path.name != ".gitkeep":
                safe_path.unlink()


def read_manifest(settings: Settings) -> dict[str, object]:
    """Read non-sensitive index telemetry for the interface."""

    manifest_path = settings.index_dir / "manifest.json"
    if not manifest_path.is_file():
        return {}
    try:
        payload = json.loads(manifest_path.read_text(encoding="utf-8"))
        return payload if isinstance(payload, dict) else {}
    except (OSError, ValueError):
        return {"persisted": True}


def render_sources(result: RAGAnswer) -> None:
    if not result.sources:
        return
    with st.expander(f"Sources ({len(result.sources)})", expanded=False):
        for source in result.sources:
            render_source_card(
                source.label,
                source.content_type,
                source.snippet,
                source.distance,
                source.image_used,
            )


def answer_with_progress(
    rag: MultimodalRAG,
    question: str,
    status: object,
    timeout_seconds: int,
) -> RAGAnswer:
    """Run generation with an elapsed-time readout and a bounded UI wait."""

    executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="vlm-answer")
    future = executor.submit(rag.answer, question)
    started = time.monotonic()
    try:
        while True:
            try:
                return future.result(timeout=1.0)
            except FutureTimeoutError:
                elapsed = int(time.monotonic() - started)
                if elapsed >= timeout_seconds:
                    future.cancel()
                    raise TimeoutError(
                        f"The model did not finish within {timeout_seconds} seconds. "
                        "Try a shorter question, restart Ollama, or switch to Gemini."
                    )
                status.update(
                    label=(
                        f"Generating a grounded answer · {elapsed}s elapsed "
                        f"· limit {timeout_seconds}s"
                    )
                )
    finally:
        executor.shutdown(wait=False, cancel_futures=True)


try:
    base_settings = Settings.from_env()
except ValueError as exc:
    st.error(f"Configuration error: {exc}")
    st.stop()

inject_immersive_ui()
st.session_state.setdefault("messages", [])
manifest = read_manifest(base_settings)
index_ready = bool(manifest)

with st.sidebar:
    render_sidebar_brand()
    render_sidebar_section("Intelligence core", "01")
    provider_labels = {"Ollama (local)": "ollama", "Gemini API": "gemini"}
    default_provider_label = (
        "Ollama (local)" if base_settings.vlm_provider == "ollama" else "Gemini API"
    )
    provider_label = st.selectbox(
        "Vision provider",
        options=list(provider_labels),
        index=list(provider_labels).index(default_provider_label),
        key="provider_select",
    )
    selected_provider = provider_labels[provider_label]

    session_api_key = ""
    if selected_provider == "gemini" and not base_settings.google_api_key:
        session_api_key = st.text_input(
            "Gemini API key",
            type="password",
            help="Kept only in this Streamlit session and never written to disk.",
            key="gemini_api_key",
        )
    elif selected_provider == "gemini":
        st.caption("Secure API credential loaded from the local environment.")

    settings = effective_settings(base_settings, selected_provider, session_api_key)
    render_model_readout(settings.vlm_model, provider_label)

    render_sidebar_section("Evidence intake", "02")
    uploads = st.file_uploader(
        "Load documents and imagery",
        type=["txt", "md", "docx", "pdf", "png", "jpg", "jpeg"],
        accept_multiple_files=True,
        help="Up to 50 MB per file. PDF visual analysis is capped by configuration.",
        key="evidence_upload",
    )
    process_clicked = st.button(
        "Build knowledge index  →",
        type="primary",
        use_container_width=True,
        disabled=not uploads,
        key="process_documents",
    )
    render_index_readout(
        index_ready,
        manifest.get("chunk_count") if manifest else None,
        str(manifest.get("created_at", "")) if manifest else "",
    )

    render_sidebar_section("Workspace control", "03")
    clear_clicked = st.button(
        "Reset knowledge base",
        use_container_width=True,
        key="clear_knowledge_base",
    )
    st.divider()
    if settings.vlm_provider == "gemini":
        st.warning(
            "Cloud route active. Use only public or synthetic files—never PHI, confidential, or proprietary data.",
            icon="⚠️",
        )
    else:
        st.info(
            "Private route active. Ollama inference and FAISS memory stay on this machine.",
            icon="🔒",
        )

if clear_clicked:
    manager = st.session_state.get("vector_manager")
    if isinstance(manager, VectorStoreManager):
        manager.clear()
    clear_runtime_data(base_settings)
    st.session_state.pop("vector_manager", None)
    st.session_state.messages = []
    st.session_state["index_notice"] = "Knowledge memory cleared. The workspace is ready for new evidence."
    st.rerun()

render_top_hud(provider_label, settings.vlm_model, index_ready)
view_mode = st.radio(
    "Application view",
    ("Workspace", "System graph"),
    horizontal=True,
    label_visibility="collapsed",
    key="app_view",
)

if process_clicked:
    if settings.vlm_provider == "gemini" and not settings.google_api_key:
        st.error("Enter a Gemini API key in the control plane or configure it in `.env`.")
    else:
        try:
            render_processing_stage()
            with st.status("Initializing the evidence pipeline…", expanded=True) as status:

                def report_progress(message: str) -> None:
                    status.update(label=message)

                vision = create_vlm(settings)
                ingestor = DocumentIngestor(settings, vision, on_progress=report_progress)
                documents = []
                warnings: list[str] = []
                visual_calls = 0
                for upload in uploads or []:
                    result = ingestor.ingest(upload.name, upload.getvalue())
                    documents.extend(result.documents)
                    warnings.extend(result.warnings)
                    visual_calls += result.visual_calls
                    st.write(f"✓ {upload.name}: {len(result.documents)} evidence section(s)")

                status.update(label="Segmenting content and preserving provenance…")
                chunks = chunk_documents(documents, settings)
                status.update(label="Embedding evidence and synchronizing FAISS memory…")
                manager = get_manager(settings)
                chunk_count = manager.rebuild(chunks)
                status.update(label="Knowledge system online", state="complete", expanded=False)

            st.session_state["index_notice"] = (
                f"Indexed {len(documents)} sections into {chunk_count} retrieval chunks. "
                f"{settings.vlm_model} completed {visual_calls} visual analysis call(s)."
            )
            st.session_state["index_warnings"] = warnings
            st.rerun()
        except IngestionError as exc:
            st.error(str(exc))
        except Exception as exc:
            st.error(f"Processing failed: {type(exc).__name__}: {exc}")

if view_mode == "System graph":
    render_architecture_diagram(settings.vlm_model, provider_label)
    st.stop()

notice = st.session_state.pop("index_notice", None)
if notice:
    st.success(notice)
for warning in st.session_state.pop("index_warnings", []):
    st.warning(warning)

if index_ready:
    render_workspace_header(
        manifest.get("chunk_count", "—"),
        provider_label,
        settings.vlm_model,
        len(st.session_state.messages),
    )
else:
    render_hero()
    render_launch_rail()

if st.session_state.messages:
    render_console_label("Conversation trace / grounded outputs")
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message["role"] == "assistant" and message.get("result"):
            render_sources(message["result"])

suggested_question = None
if index_ready:
    render_console_label("Suggested investigations")
    suggestion_columns = st.columns(3)
    with suggestion_columns[0]:
        if st.button("Summarize the indexed evidence", use_container_width=True, key="suggest_summary"):
            suggested_question = "Summarize the indexed evidence and highlight the most important findings."
    with suggestion_columns[1]:
        if st.button("Describe the strongest visual evidence", use_container_width=True, key="suggest_visual"):
            suggested_question = "Describe the strongest visual evidence and explain why it matters."
    with suggestion_columns[2]:
        if st.button("Extract risks and recommended actions", use_container_width=True, key="suggest_actions"):
            suggested_question = "What risks, decisions, and recommended actions are supported by the evidence?"

typed_question = st.chat_input(
    "Ask the evidence field…" if index_ready else "Build a knowledge index to activate the evidence console",
    disabled=not index_ready,
)
question = suggested_question or typed_question
if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        if settings.vlm_provider == "gemini" and not settings.google_api_key:
            answer_text = "Configure a Gemini API key before asking a question."
            st.error(answer_text)
            st.session_state.messages.append({"role": "assistant", "content": answer_text})
        else:
            try:
                with st.status(
                    f"Opening the evidence field with {settings.vlm_model}…",
                    expanded=True,
                ) as answer_status:
                    answer_status.update(
                        label="Loading vector memory and checking the model…"
                    )
                    manager = get_manager(settings)
                    vision = create_vlm(settings)
                    rag = MultimodalRAG(settings, manager, vision)
                    answer_status.update(
                        label=(
                            "Retrieving sources and generating a grounded answer "
                            f"· limit {settings.vlm_timeout_seconds}s"
                        )
                    )
                    result = answer_with_progress(
                        rag,
                        question,
                        answer_status,
                        settings.vlm_timeout_seconds,
                    )
                    answer_status.update(
                        label="Grounded answer ready",
                        state="complete",
                        expanded=False,
                    )
                st.markdown(result.answer)
                render_sources(result)
                st.session_state.messages.append(
                    {"role": "assistant", "content": result.answer, "result": result}
                )
            except TimeoutError as exc:
                answer_text = str(exc)
                st.error(answer_text)
                st.session_state.messages.append(
                    {"role": "assistant", "content": answer_text}
                )
            except Exception as exc:
                answer_text = f"Unable to answer: {type(exc).__name__}: {exc}"
                st.error(answer_text)
                st.session_state.messages.append({"role": "assistant", "content": answer_text})
