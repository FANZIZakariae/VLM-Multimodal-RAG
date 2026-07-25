"""Reusable presentation layer for the immersive Streamlit workspace."""

from __future__ import annotations

from html import escape
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components


AMBIENT_HTML = """
<div class="vlm-ambient" aria-hidden="true">
  <svg class="vlm-ambient-paths" viewBox="0 0 1400 900" preserveAspectRatio="none">
    <path d="M0,210 C250,100 420,350 680,250 S1080,85 1400,210" />
    <path d="M0,695 C300,810 500,560 760,650 S1110,815 1400,665" />
    <path d="M560,0 C480,210 780,320 670,480 S420,720 550,900" />
    <circle r="3" fill="#71f7c5">
      <animateMotion dur="13s" repeatCount="indefinite" path="M0,210 C250,100 420,350 680,250 S1080,85 1400,210" />
    </circle>
    <circle r="2.5" fill="#b9a1ff">
      <animateMotion dur="17s" repeatCount="indefinite" path="M0,695 C300,810 500,560 760,650 S1110,815 1400,665" />
    </circle>
  </svg>
  <span class="vlm-coordinate c1">VECTOR FIELD / 01</span>
  <span class="vlm-coordinate c2">CONTEXT LAYER / ONLINE</span>
  <span class="vlm-coordinate c3">MULTIMODAL INTELLIGENCE</span>
</div>
"""


def inject_immersive_ui() -> None:
    """Load the visual system and persistent spatial background."""

    css_path = Path(__file__).with_name("immersive.css")
    st.markdown(f"<style>{css_path.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)
    st.markdown(AMBIENT_HTML, unsafe_allow_html=True)


def render_sidebar_brand() -> None:
    st.markdown(
        """
        <div class="vlm-brand">
          <div class="vlm-brand-mark">VLM</div>
          <div class="vlm-brand-copy">
            <small>Multimodal systems</small>
            <strong>RAG Intelligence</strong>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar_section(label: str, number: str) -> None:
    st.markdown(
        f'<div class="vlm-section-label"><span>{escape(label)}</span><b>{escape(number)}</b></div>',
        unsafe_allow_html=True,
    )


def render_model_readout(model: str, provider: str) -> None:
    st.markdown(
        f"""
        <div class="vlm-readout">
          <i class="vlm-readout-dot"></i>
          <div><small>{escape(provider)} runtime</small><strong>{escape(model)}</strong></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_index_readout(ready: bool, chunks: object = None, created_at: str = "") -> None:
    state = f"{chunks} retrieval chunks" if ready and chunks is not None else "Awaiting document build"
    note = created_at[:19].replace("T", " · ") if ready and created_at else "No persisted index"
    waiting = "" if ready else " is-waiting"
    st.markdown(
        f"""
        <div class="vlm-readout">
          <i class="vlm-readout-dot{waiting}"></i>
          <div><small>{escape(note)}</small><strong>{escape(state)}</strong></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_top_hud(provider: str, model: str, ready: bool) -> None:
    status = "INDEX ONLINE" if ready else "READY TO INGEST"
    waiting = "" if ready else " is-waiting"
    st.markdown(
        f"""
        <div class="vlm-hud">
          <div class="vlm-hud-brand">
            <b>VLM / RAG</b><i></i><span>Multimodal intelligence laboratory</span>
          </div>
          <div class="vlm-hud-state{waiting}">
            <i></i>{escape(status)} · {escape(provider.upper())} / {escape(model)}
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_hero() -> None:
    st.markdown(
        """
        <section class="vlm-hero">
          <div class="vlm-hero-copy">
            <span class="vlm-eyebrow">Evidence engine / interactive workspace</span>
            <h1>Evidence in.<br><span>Decisions out.</span></h1>
            <p>One intelligence surface for documents and images. Build a private vector index, retrieve the right context, and ask a vision-language model to explain the evidence.</p>
            <div class="vlm-hero-metrics">
              <span><b>07</b> FILE FORMATS</span>
              <span><b>LOCAL</b> VECTOR MEMORY</span>
              <span><b>VLM</b> GROUNDED ANSWERS</span>
            </div>
          </div>
          <div class="vlm-core-scene" aria-label="Multimodal retrieval system visualization">
            <div class="vlm-scene-world">
              <div class="vlm-orbit o1"></div>
              <div class="vlm-orbit o2"></div>
              <div class="vlm-orbit o3"></div>
              <div class="vlm-core-ball"><div><small>MULTIMODAL</small><strong>VLM</strong></div></div>
              <div class="vlm-doc-node pdf"><small>DOCUMENT / 04 PAGES</small>PDF</div>
              <div class="vlm-doc-node image"><small>VISUAL EVIDENCE</small>IMAGE</div>
              <div class="vlm-doc-node docx"><small>STRUCTURED TEXT</small>DOCX</div>
              <div class="vlm-doc-node answer"><small>GROUNDED OUTPUT</small>ANSWER [01]</div>
              <span class="vlm-scene-tag t1">INGEST → RETRIEVE</span>
              <span class="vlm-scene-tag t2">DRAG SPACE / LIVE CORE</span>
            </div>
          </div>
        </section>
        """,
        unsafe_allow_html=True,
    )


def render_launch_rail() -> None:
    st.markdown(
        """
        <div class="vlm-launch-rail">
          <div class="vlm-launch-step"><b>01</b><div><strong>Load evidence</strong><span>Add PDFs, documents, or inspection imagery from the control plane.</span></div></div>
          <div class="vlm-launch-step"><b>02</b><div><strong>Build intelligence</strong><span>Extract, describe, chunk, embed, and persist a local FAISS memory.</span></div></div>
          <div class="vlm-launch-step"><b>03</b><div><strong>Interrogate context</strong><span>Ask grounded questions and inspect every supporting source.</span></div></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_workspace_header(chunks: object, provider: str, model: str, message_count: int) -> None:
    st.markdown(
        f"""
        <section class="vlm-workspace-header">
          <div class="vlm-workspace-title">
            <span class="vlm-eyebrow">Knowledge console / index online</span>
            <h1>Explore the evidence field.</h1>
            <p>The workspace is connected to your real retrieval pipeline. Every answer can combine indexed text, extracted document structure, and visual analysis.</p>
          </div>
          <div class="vlm-workspace-stats">
            <div class="vlm-workspace-stat"><small>Vector memory</small><strong>{escape(str(chunks))} CHUNKS</strong></div>
            <div class="vlm-workspace-stat"><small>Provider</small><strong>{escape(provider.upper())}</strong></div>
            <div class="vlm-workspace-stat"><small>Vision core</small><strong>{escape(model)}</strong></div>
            <div class="vlm-workspace-stat"><small>Conversation</small><strong>{message_count:02d} EVENTS</strong></div>
          </div>
        </section>
        """,
        unsafe_allow_html=True,
    )


def render_console_label(text: str) -> None:
    st.markdown(f'<div class="vlm-console-label">{escape(text)}</div>', unsafe_allow_html=True)


def render_processing_stage() -> None:
    st.markdown(
        """
        <div class="vlm-process-stage">
          <div><strong>Knowledge pipeline active</strong><span>Parsing evidence · visual analysis · vector memory synchronization</span></div>
          <div class="vlm-process-wave" aria-hidden="true"><i></i><i></i><i></i><i></i></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_source_card(
    label: str,
    content_type: str,
    snippet: str,
    distance: float,
    image_used: bool,
) -> None:
    file_type = content_type.split("/")[-1].upper()[:6] or "FILE"
    visual = " · VISUAL CONTEXT" if image_used else ""
    st.markdown(
        f"""
        <div class="vlm-source-card">
          <div class="vlm-source-type">{escape(file_type)}</div>
          <div class="vlm-source-copy">
            <strong>{escape(label)}</strong>
            <small>{escape(content_type.upper())}{visual}</small>
            <p>{escape(snippet)}</p>
          </div>
          <span class="vlm-source-score">Δ {distance:.3f}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_architecture_diagram(model: str, provider: str) -> None:
    """Render a node-first architecture canvas for explaining the live system."""

    safe_model = escape(model)
    safe_provider = escape(provider.upper())
    components.html(
        f"""
        <style>
          * {{ box-sizing: border-box; }}
          html, body {{ margin: 0; background: transparent; color: #edfff8; font-family: Inter, Segoe UI, sans-serif; overflow: hidden; }}
          .vlm-graph-shell {{ overflow: hidden; height: 700px; border: 1px solid rgba(112,247,197,.17); border-radius: 22px; background: rgba(2,18,14,.97); box-shadow: inset 0 1px rgba(255,255,255,.025); }}
          .vlm-graph-toolbar {{ display: flex; align-items: center; justify-content: space-between; gap: 16px; height: 58px; padding: 0 18px; border-bottom: 1px solid rgba(112,247,197,.13); background: rgba(5,28,21,.95); }}
          .vlm-graph-toolbar strong {{ color: #dffff2; font: 800 11px Consolas, monospace; letter-spacing: .13em; }}
          .vlm-graph-toolbar span {{ color: #6f9989; font: 9px Consolas, monospace; letter-spacing: .08em; }}
          .vlm-graph-live {{ display: flex; align-items: center; gap: 8px; }}
          .vlm-graph-live i {{ width: 7px; height: 7px; border-radius: 50%; background: #71f7c5; box-shadow: 0 0 12px #71f7c5; animation: pulse 1.8s ease-in-out infinite; }}
          .vlm-graph-canvas {{ --mx: 50%; --my: 50%; height: 642px; position: relative; background-image: radial-gradient(rgba(98,230,181,.18) .8px, transparent .8px); background-size: 24px 24px; }}
          .vlm-graph-canvas::after {{ content: ""; position: absolute; inset: 0; pointer-events: none; background: radial-gradient(circle 190px at var(--mx) var(--my), rgba(112,247,197,.075), transparent 70%); transition: opacity .2s ease; }}
          .vlm-graph-canvas svg {{ width: 100%; height: 100%; display: block; position: relative; z-index: 1; }}
          .vlm-edge {{ fill: none; stroke: rgba(108,238,190,.35); stroke-width: 1.4; stroke-dasharray: 5 8; }}
          .vlm-edge.secondary {{ stroke: rgba(185,161,255,.33); }}
          .vlm-edge.hot {{ stroke: rgba(112,247,197,.7); stroke-dasharray: none; filter: drop-shadow(0 0 5px rgba(112,247,197,.5)); }}
          .vlm-node rect {{ fill: rgba(5,29,22,.97); stroke: rgba(112,247,197,.33); stroke-width: 1.2; rx: 9; }}
          .vlm-node.source rect {{ stroke: rgba(255,137,120,.5); }}
          .vlm-node.vision rect {{ stroke: rgba(185,161,255,.58); }}
          .vlm-node.output rect {{ fill: rgba(13,58,43,.98); stroke: rgba(112,247,197,.7); }}
          .vlm-node text {{ fill: #d9f8ed; font: 700 12px Consolas, monospace; }}
          .vlm-node .node-kicker {{ fill: #6e9a89; font-size: 7px; letter-spacing: 1.4px; }}
          .vlm-node .node-sub {{ fill: #709185; font-size: 8px; font-weight: 400; }}
          .vlm-node {{ cursor: crosshair; transition: filter .18s ease; }}
          .vlm-node:hover {{ filter: drop-shadow(0 0 9px rgba(112,247,197,.48)); }}
          .vlm-node:hover rect {{ stroke: #71f7c5; }}
          .vlm-router polygon {{ fill: rgba(6,39,29,.98); stroke: rgba(112,247,197,.55); }}
          .vlm-router text {{ fill: #dffff2; font: 700 10px Consolas, monospace; }}
          .vlm-packet {{ fill: #71f7c5; filter: drop-shadow(0 0 7px #71f7c5); }}
          @keyframes pulse {{ 50% {{ opacity: .35; transform: scale(.74); }} }}
          @media (max-width: 700px) {{
            html, body {{ overflow-x: auto; }}
            .vlm-graph-shell {{ width: 980px; }}
          }}
          @media (prefers-reduced-motion: reduce) {{ * {{ animation-duration: .001ms !important; animation-iteration-count: 1 !important; }} }}
        </style>
        <section class="vlm-graph-shell">
          <div class="vlm-graph-toolbar">
            <div class="vlm-graph-live"><i></i><strong>RAG GRAPH</strong><span>/ LIVE SYSTEM MAP</span></div>
            <span>INGESTION LANE · RETRIEVAL LANE · {safe_provider} RUNTIME</span>
          </div>
          <div class="vlm-graph-canvas">
            <svg viewBox="0 0 1180 650" role="img" aria-label="Multimodal RAG system workflow">
              <defs>
                <filter id="softGlow"><feGaussianBlur stdDeviation="3" result="blur"/><feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
                <linearGradient id="laneGlow" x1="0" x2="1"><stop offset="0" stop-color="#71f7c5" stop-opacity="0"/><stop offset=".5" stop-color="#71f7c5" stop-opacity=".1"/><stop offset="1" stop-color="#71f7c5" stop-opacity="0"/></linearGradient>
              </defs>
              <rect x="24" y="34" width="1132" height="248" rx="20" fill="url(#laneGlow)" opacity=".55"/>
              <text x="52" y="67" fill="#6c9988" font-family="Consolas" font-size="8" letter-spacing="2">INDEX BUILD / MULTIMODAL INGESTION</text>
              <text x="52" y="343" fill="#6c9988" font-family="Consolas" font-size="8" letter-spacing="2">ANSWER RUN / RETRIEVAL + GENERATION</text>

              <path id="e1" class="vlm-edge" d="M162 120 C195 120 194 138 224 138"/>
              <path id="e2" class="vlm-edge" d="M162 198 C194 198 195 159 224 159"/>
              <path id="e3" class="vlm-edge secondary" d="M162 267 C194 267 198 218 224 218"/>
              <path id="e4" class="vlm-edge" d="M374 153 C420 153 414 177 456 177"/>
              <path id="e5" class="vlm-edge secondary" d="M374 225 C417 225 421 192 456 192"/>
              <path id="e6" class="vlm-edge hot" d="M606 183 L670 183"/>
              <path id="e7" class="vlm-edge hot" d="M820 183 L884 183"/>
              <path id="e8" class="vlm-edge" d="M166 439 L235 439"/>
              <path id="e9" class="vlm-edge hot" d="M385 439 L448 439"/>
              <path id="e10" class="vlm-edge" d="M598 439 L656 439"/>
              <path id="e11" class="vlm-edge secondary" d="M748 439 C792 439 785 394 826 394"/>
              <path id="e12" class="vlm-edge" d="M748 439 C792 439 785 500 826 500"/>
              <path id="e13" class="vlm-edge hot" d="M976 448 L1029 448"/>
              <path id="e14" class="vlm-edge" d="M959 210 C940 304 720 313 523 409"/>

              <g class="vlm-node source" transform="translate(52 90)"><rect width="110" height="60"/><text class="node-kicker" x="13" y="18">FILE</text><text x="13" y="39">PDF</text></g>
              <g class="vlm-node source" transform="translate(52 168)"><rect width="110" height="60"/><text class="node-kicker" x="13" y="18">FILE</text><text x="13" y="39">DOCX / TEXT</text></g>
              <g class="vlm-node vision" transform="translate(52 246)"><rect width="110" height="60"/><text class="node-kicker" x="13" y="18">VISUAL</text><text x="13" y="39">IMAGE</text></g>

              <g class="vlm-node" transform="translate(224 112)"><rect width="150" height="70"/><text class="node-kicker" x="14" y="18">EXTRACT</text><text x="14" y="39">Document parser</text><text class="node-sub" x="14" y="56">PDF · DOCX · TXT</text></g>
              <g class="vlm-node vision" transform="translate(224 199)"><rect width="150" height="70"/><text class="node-kicker" x="14" y="18">VISION</text><text x="14" y="39">Visual analysis</text><text class="node-sub" x="14" y="56">page + image context</text></g>
              <g class="vlm-node" transform="translate(456 148)"><rect width="150" height="70"/><text class="node-kicker" x="14" y="18">TRANSFORM</text><text x="14" y="39">Chunk + metadata</text><text class="node-sub" x="14" y="56">grounding envelope</text></g>
              <g class="vlm-node" transform="translate(670 148)"><rect width="150" height="70"/><text class="node-kicker" x="14" y="18">EMBED</text><text x="14" y="39">Vectorize</text><text class="node-sub" x="14" y="56">multilingual space</text></g>
              <g class="vlm-node output" transform="translate(884 175)"><rect width="150" height="70"/><text class="node-kicker" x="14" y="18">MEMORY</text><text x="14" y="39">FAISS index</text><text class="node-sub" x="14" y="56">vectors + provenance</text></g>

              <g class="vlm-node source" transform="translate(52 404)"><rect width="114" height="70"/><text class="node-kicker" x="14" y="18">INPUT</text><text x="14" y="39">User question</text><text class="node-sub" x="14" y="56">natural language</text></g>
              <g class="vlm-node" transform="translate(235 404)"><rect width="150" height="70"/><text class="node-kicker" x="14" y="18">EMBED</text><text x="14" y="39">Query vector</text><text class="node-sub" x="14" y="56">same vector space</text></g>
              <g class="vlm-node output" transform="translate(448 404)"><rect width="150" height="70"/><text class="node-kicker" x="14" y="18">RETRIEVE</text><text x="14" y="39">Top-k evidence</text><text class="node-sub" x="14" y="56">text + visual links</text></g>
              <g class="vlm-router" transform="translate(656 390)"><polygon points="46,0 92,49 46,98 0,49"/><text x="21" y="46">ROUTE</text><text x="27" y="62">VLM</text></g>
              <g class="vlm-node vision" transform="translate(826 359)"><rect width="150" height="70"/><text class="node-kicker" x="14" y="18">MODEL</text><text x="14" y="39">{safe_model}</text><text class="node-sub" x="14" y="56">{safe_provider} generation</text></g>
              <g class="vlm-node" transform="translate(826 465)"><rect width="150" height="70"/><text class="node-kicker" x="14" y="18">GROUND</text><text x="14" y="39">Context builder</text><text class="node-sub" x="14" y="56">sources + citations</text></g>
              <g class="vlm-node output" transform="translate(1029 413)"><rect width="120" height="70"/><text class="node-kicker" x="14" y="18">OUTPUT</text><text x="14" y="39">Answer</text><text class="node-sub" x="14" y="56">grounded result</text></g>

              <circle class="vlm-packet" r="4"><animateMotion dur="2.7s" repeatCount="indefinite"><mpath href="#e4"/></animateMotion></circle>
              <circle class="vlm-packet" r="4"><animateMotion dur="2.1s" begin="-.8s" repeatCount="indefinite"><mpath href="#e6"/></animateMotion></circle>
              <circle class="vlm-packet" r="4"><animateMotion dur="2.4s" begin="-1.3s" repeatCount="indefinite"><mpath href="#e10"/></animateMotion></circle>
              <circle class="vlm-packet" r="4"><animateMotion dur="2s" begin="-.4s" repeatCount="indefinite"><mpath href="#e13"/></animateMotion></circle>
            </svg>
          </div>
        </section>
        <script>
          const canvas = document.querySelector('.vlm-graph-canvas');
          canvas.addEventListener('pointermove', (event) => {{
            const box = canvas.getBoundingClientRect();
            canvas.style.setProperty('--mx', `${{event.clientX - box.left}}px`);
            canvas.style.setProperty('--my', `${{event.clientY - box.top}}px`);
          }});
          canvas.addEventListener('pointerleave', () => {{
            canvas.style.setProperty('--mx', '50%');
            canvas.style.setProperty('--my', '50%');
          }});
        </script>
        """,
        height=704,
        scrolling=True,
    )
