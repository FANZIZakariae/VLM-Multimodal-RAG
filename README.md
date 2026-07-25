# Assistant RAG Multimodal

A small multimodal Retrieval-Augmented Generation (RAG) application built with
Qwen3-VL through local Ollama by default, optional Gemini, LangChain,
multilingual sentence embeddings, FAISS, and Streamlit.

The MVP accepts PDF, DOCX, TXT, Markdown, PNG, and JPEG files. It extracts
native document text, asks the selected VLM to describe images and rendered PDF
pages, indexes the combined information locally, and answers questions using
retrieved text and relevant source images.

## What the MVP demonstrates

- Multimodal understanding of standalone images and PDF pages
- Native text and DOCX table extraction
- Multilingual semantic retrieval
- Local FAISS persistence
- Grounded answers with source filenames and PDF page numbers
- Fully local Qwen3-VL mode with no API key
- Optional Gemini provider and session-only API-key entry
- Workspace-confined uploads, caches, temporary files, and model downloads

## Architecture

```text
PDF / DOCX / TXT / images
          |
          +-- native text extraction
          +-- Qwen3-VL / Gemini visual description and OCR
                         |
                  LangChain documents
                         |
              recursive text chunking
                         |
       multilingual local sentence embeddings
                         |
                    FAISS index
                         |
Question --> top-k retrieval --> context + relevant images
                         |
                  selected VLM
                         |
                answer + source list
```

This is a transparent RAG pipeline. The VLM is not asked to search an entire
uploaded document at question time: FAISS first selects the relevant chunks and
associated images.

## Requirements

- Windows with Python 3.11 or newer
- Ollama running at `http://127.0.0.1:11434`
- The local instruct model installed with `ollama run qwen3-vl:2b-instruct`
- Internet access during initial Python/embedding setup
- Optional: a Gemini API key for the Gemini provider

The embedding model runs on CPU. Qwen3-VL uses the available GPU through
Ollama; the tested 2B model uses approximately 1 GB of GPU memory.

## Installation

From PowerShell in this repository:

```powershell
.\setup.ps1
```

All Python packages are installed in `.venv`. Setup also downloads the
multilingual embedding model once. Normal application runs load that model
offline. The setup and runtime scripts, with `sitecustomize.py` as an
application-level safeguard, route pip, Hugging Face, sentence-transformer,
Torch, and temporary caches into `data/` inside this workspace.

## Model providers

**Ollama is the default and requires no API key.** Start Ollama, make sure
`qwen3-vl:2b-instruct` is installed, then run the application.

To use Gemini instead, select **Gemini API** in the sidebar and enter a key in
the password field. It remains in the Streamlit session and is not written to
disk.

Alternatively:

```powershell
Copy-Item .env.example .env
```

Then edit `.env` and set:

```dotenv
GOOGLE_API_KEY=your_key_here
```

`.env` is excluded by `.gitignore`. Never commit or paste a real key into
source code.

## Run

```powershell
.\run.ps1
```

Open the local URL displayed by Streamlit, usually `http://localhost:8501`.

1. Keep the default **Ollama (local)** provider.
2. Upload one or more supported files.
3. Select **Process documents**.
4. Ask questions in the chat box.
5. Expand **Sources** below an answer to inspect retrieved evidence.

The `samples/` directory includes a synthetic text file, chart image, and
two-page PDF. Useful validation questions include:

- `What is the project code?`
- `What was the Q3 quality score?`
- `By how many percentage points did Q3 exceed the target?`

## Validation

Run the unit and integration-level local tests:

```powershell
.\test.ps1
```

The tests validate:

- Workspace path confinement
- TXT, DOCX, image, and multipage PDF ingestion
- PDF page metadata and visual-page limits
- FAISS build, retrieval, save, reload, and clearing
- Passing a retrieved PDF image into the multimodal answer call
- Source labels and citations

The automated suite uses fake VLM responses and deterministic embeddings, so it
does not call Ollama or Gemini and does not download the production embedding
model.

For a live validation, use one public image and a short public or synthetic PDF:

1. Ask a question answered by PDF text.
2. Ask a question about a chart or visible value.
3. Ask an unrelated question and confirm the assistant reports insufficient
   indexed information.
4. Restart Streamlit and confirm the persisted FAISS index is reloaded.

A repeatable live local-model smoke test is also included:

```powershell
.\.venv\Scripts\python .\scripts\ollama_smoke.py index
.\.venv\Scripts\python .\scripts\ollama_smoke.py query
```

It uses `samples/sample_chart.png` and writes its temporary FAISS index only
under `data/tmp/ollama_smoke/`.

## Configuration

Configuration lives in `.env`:

| Variable | Default | Purpose |
|---|---:|---|
| `VLM_PROVIDER` | `ollama` | `ollama` or `gemini` |
| `OLLAMA_MODEL` | `qwen3-vl:2b-instruct` | Local vision model optimized for direct answers |
| `OLLAMA_BASE_URL` | `http://127.0.0.1:11434` | Ollama API endpoint |
| `GEMINI_MODEL` | `gemini-3.5-flash-lite` | Optional Gemini model |
| `EMBEDDING_MODEL` | `paraphrase-multilingual-MiniLM-L12-v2` | Local embedding model |
| `CHUNK_SIZE` | `800` | Approximate characters per chunk |
| `CHUNK_OVERLAP` | `120` | Characters shared by adjacent chunks |
| `RETRIEVAL_TOP_K` | `4` | Chunks sent to the VLM |
| `MAX_VISUAL_PAGES` | `3` | PDF pages visually analyzed per file |
| `MAX_PROMPT_IMAGES` | `2` | Retrieved images sent with a question |

The visual-page cap controls local inference latency or API usage. Native text
from later PDF pages is still indexed.

## Local storage

Runtime data is intentionally limited to:

```text
data/uploads/       uploaded and normalized files
data/page_images/   rendered PDF pages
data/faiss_index/   persisted FAISS files
data/model_cache/   embedding and package caches
data/tmp/           temporary files
```

The **Clear knowledge base** button removes generated uploads, PDF page images,
and the FAISS index. It does not modify files outside these runtime directories.

## Privacy and limitations

Local Ollama processing does not send documents to an external model API.
However, this MVP is not approved as a production system for patient data or
PHI. When using Gemini, use only public or synthetic demonstration data.

This is an MVP, not a production document platform:

- There is no authentication or multi-user isolation.
- The index represents the latest processed upload selection.
- PDF visual analysis is capped.
- Retrieval uses generated textual visual descriptions rather than a dedicated
  cross-modal embedding model.
- Citations identify retrieved sources but are not independently fact-checked.
- Scanned handwriting and dense tables depend on VLM readability.
