<div align="center">

# Private Multimodal RAG

### Grounded answers across technical reports, tables, and inspection images

A local-first knowledge assistant that combines **document parsing, visual understanding, semantic retrieval, and source-aware generation** across PDF, DOCX, text, and image collections.

<br />

<a href="https://fanzizakariae.github.io/VLM-Multimodal-RAG/">
  <img src="https://img.shields.io/badge/OPEN_LIVE_DEMO-7C3AED?style=for-the-badge&logo=githubpages&logoColor=white" alt="Open live demo" />
</a>
&nbsp;
<a href="#system-architecture">
  <img src="https://img.shields.io/badge/EXPLORE_ARCHITECTURE-172B4D?style=for-the-badge&logo=mermaid&logoColor=white" alt="Explore architecture" />
</a>
&nbsp;
<a href="mailto:zakariafanzi3@gmail.com">
  <img src="https://img.shields.io/badge/DISCUSS_A_PROJECT-0B7285?style=for-the-badge&logo=gmail&logoColor=white" alt="Discuss a project" />
</a>

<br /><br />

![Python](https://img.shields.io/badge/Python-3.11+-3B82F6?style=flat-square&logo=python&logoColor=white)
![Ollama](https://img.shields.io/badge/Ollama-Local_Inference-111827?style=flat-square&logo=ollama&logoColor=white)
![Qwen3-VL](https://img.shields.io/badge/Qwen3--VL-Multimodal_AI-7C3AED?style=flat-square)
![LangChain](https://img.shields.io/badge/LangChain-RAG_Orchestration-1C3C3C?style=flat-square&logo=langchain&logoColor=white)
![FAISS](https://img.shields.io/badge/FAISS-Vector_Retrieval-0467DF?style=flat-square)
![Streamlit](https://img.shields.io/badge/Streamlit-Interactive_App-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)
![Local First](https://img.shields.io/badge/LOCAL_FIRST-Private_by_default-059669?style=flat-square)

</div>

<br />

<a href="https://fanzizakariae.github.io/VLM-Multimodal-RAG/">
  <img src="docs/assets/multimodal-rag-demo.png" alt="Private multimodal RAG interactive demonstration" width="100%" />
</a>

<p align="center">
  <sub>Click the preview to investigate a fictional industrial maintenance case.</sub>
</p>

> [!IMPORTANT]
> **Portfolio transparency:** the public GitHub Pages experience is a static simulation with fictional documents and pre-scripted responses. It never reads or uploads selected files. This repository contains the functional Streamlit, LangChain, FAISS, Ollama/Qwen3-VL, and optional Gemini implementation.

---

## The business problem

Operational knowledge is rarely contained in a single clean text file. Maintenance teams, analysts, and support engineers work across reports, manuals, tables, scanned pages, diagrams, and inspection photographs. Conventional text search misses visual evidence, while a generic chatbot may answer without showing where the information came from.

<table>
  <tr>
    <td width="33%" align="center">
      <h3>📚 Mixed knowledge</h3>
      <p>Text, tables, PDF pages, and images must be investigated together.</p>
    </td>
    <td width="33%" align="center">
      <h3>🔒 Sensitive documents</h3>
      <p>Some organizations cannot send internal files to an external model provider.</p>
    </td>
    <td width="33%" align="center">
      <h3>📎 Verifiable answers</h3>
      <p>Users need filenames, page numbers, and relevant visual evidence—not unsupported prose.</p>
    </td>
  </tr>
</table>

This project demonstrates a practical response: **retrieve the smallest relevant evidence set, preserve its source metadata, and let the selected VLM answer from that context.**

---

## At a glance

<table>
  <tr>
    <td width="50%">
      <h3>👁️ Multimodal ingestion</h3>
      <p>Accepts PDF, DOCX, TXT, Markdown, PNG, and JPEG files. Native text extraction is combined with VLM descriptions of standalone images and rendered PDF pages.</p>
    </td>
    <td width="50%">
      <h3>🏠 Private by default</h3>
      <p>Qwen3-VL runs locally through Ollama by default. An optional Gemini adapter is available when cloud inference is acceptable.</p>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <h3>🌍 Multilingual retrieval</h3>
      <p>Local sentence embeddings index multilingual text and visual descriptions in a persistent FAISS knowledge base.</p>
    </td>
    <td width="50%">
      <h3>🧾 Source-aware answers</h3>
      <p>Retrieved evidence retains filenames, PDF page numbers, and relevant page images so users can inspect the context behind an answer.</p>
    </td>
  </tr>
</table>

---

## Where this solution creates value

| Team | Example question | Expected value |
|---|---|---|
| **Industrial maintenance** | “Which observed condition conflicts with the safety procedure?” | Connect inspection images with report and manual evidence |
| **Quality assurance** | “What did the report record, and where is it documented?” | Accelerate traceable incident review |
| **Technical support** | “Which procedure applies to this component?” | Retrieve relevant guidance without opening every document |
| **Insurance and inspection** | “Which visual evidence supports the reported damage?” | Bring images and written claims into one investigation |
| **Research and consulting** | “What conclusion is supported across these reports and charts?” | Synthesize mixed evidence with source references |
| **Internal knowledge teams** | “Can this be answered from our private documentation?” | Provide a local alternative to external document chat services |

---

## More than a PDF chatbot

<table>
  <tr>
    <th>Typical document chatbot</th>
    <th>This project</th>
  </tr>
  <tr>
    <td>Primarily extracts text</td>
    <td>Combines native text, DOCX tables, standalone images, and rendered PDF-page analysis</td>
  </tr>
  <tr>
    <td>May send every document to a cloud provider</td>
    <td>Supports fully local inference through Ollama and Qwen3-VL</td>
  </tr>
  <tr>
    <td>Answers from a large undifferentiated prompt</td>
    <td>FAISS retrieves a small set of relevant chunks and associated images first</td>
  </tr>
  <tr>
    <td>Returns a generic source list</td>
    <td>Preserves source filenames and PDF page metadata</td>
  </tr>
  <tr>
    <td>Hides implementation boundaries</td>
    <td>Documents privacy behavior, retrieval strategy, and current limitations explicitly</td>
  </tr>
</table>

---

## System architecture

```mermaid
flowchart LR
    A[PDF / DOCX / TXT / Images] --> B1[Native text extraction]
    A --> B2[Visual page and image analysis]
    B2 --> C[Qwen3-VL local or Gemini]
    B1 --> D[LangChain documents]
    C --> D
    D --> E[Chunk + source metadata]
    E --> F[Multilingual embeddings]
    F --> G[(Persistent FAISS index)]

    Q[User question] --> H[Query embedding]
    H --> G
    G --> I[Top-k text + relevant images]
    I --> J[Grounded VLM prompt]
    J --> K[Answer + source references]
```

<p align="center">
  <strong>The VLM never needs to search the entire collection at question time.</strong><br />
  <sub>Retrieval narrows the evidence before generation.</sub>
</p>

---

## Privacy and trust design

| Design choice | Why it matters |
|---|---|
| **Ollama as the default provider** | Documents can remain on the local machine |
| **Session-only Gemini key entry** | Optional cloud credentials do not need to be persisted |
| **Workspace-confined runtime folders** | Uploads, indexes, caches, and temporary files stay under `data/` |
| **Source metadata preservation** | Answers can point back to filenames and PDF pages |
| **Explicit knowledge-base clearing** | Generated runtime content can be removed from the interface |
| **Unsupported-question validation** | The expected behavior is to acknowledge insufficient indexed evidence |
| **Synthetic public demonstration** | Visitors can inspect the product experience without exposing private files or API keys |

> [!CAUTION]
> Local processing does not make an application automatically compliant with regulated-data requirements. This MVP is not approved for patient data, PHI, or other regulated information.

---

## Real application vs. public demonstration

| Capability | Local Streamlit application | GitHub Pages demo |
|---|:---:|:---:|
| Reads uploaded document contents | ✅ | ❌ |
| Creates embeddings and FAISS index | ✅ | Simulated |
| Calls Qwen3-VL or Gemini | ✅ | ❌ |
| Produces model-generated answers | ✅ | Pre-scripted |
| Preserves filenames and page metadata | ✅ | Illustrated with fictional sources |
| Safe to explore without setup or keys | Requires local setup | ✅ |

---

## Repository tour

```text
VLM-Multimodal-RAG/
├── app.py                    Streamlit entry point
├── src/
│   ├── ingestion.py         PDF, DOCX, text, and image processing
│   ├── models.py            Ollama/Qwen3-VL and Gemini adapters
│   ├── vectorstore.py       Embeddings and persistent FAISS storage
│   ├── rag.py               Retrieval, multimodal context, and answers
│   └── ui.py                Interactive application experience
├── tests/                    Ingestion, retrieval, models, and path-safety checks
├── samples/                  Synthetic validation documents
├── scripts/                  Model cache and live Ollama smoke utilities
├── demo/                     Static client-facing portfolio presentation
└── data/                     Workspace-confined runtime storage
```

---

<details open>
<summary><strong>⚡ Quick start — local Qwen3-VL</strong></summary>

### Requirements

- Windows with Python 3.11 or newer
- Ollama available at `http://127.0.0.1:11434`
- `qwen3-vl:2b-instruct` installed in Ollama
- Internet access during the initial Python and embedding setup

```powershell
ollama run qwen3-vl:2b-instruct
./setup.ps1
./run.ps1
```

Open the Streamlit address displayed in the terminal, usually `http://localhost:8501`.

1. Keep **Ollama (local)** selected.
2. Upload one or more supported files.
3. Select **Process documents**.
4. Ask a question.
5. Expand **Sources** to inspect the retrieved evidence.

</details>

<details>
<summary><strong>☁️ Optional Gemini provider</strong></summary>

Select **Gemini API** in the application and enter the key in the password field. The key remains in the Streamlit session and is not written to disk.

Alternatively:

```powershell
Copy-Item .env.example .env
```

Then configure:

```dotenv
GOOGLE_API_KEY=your_key_here
```

`.env` is excluded by `.gitignore`. Never commit a real key.

</details>

<details>
<summary><strong>✅ Validate the implementation</strong></summary>

```powershell
./test.ps1
```

The automated suite validates workspace confinement, supported ingestion formats, PDF page metadata, visual-page limits, FAISS build and persistence, relevant-image forwarding, and source labels without calling a production model.

For a repeatable live local-model smoke test:

```powershell
./.venv/Scripts/python ./scripts/ollama_smoke.py index
./.venv/Scripts/python ./scripts/ollama_smoke.py query
```

</details>

---

## Useful demonstration questions

The repository includes a synthetic report, chart, and image collection:

| Investigation type | Example question |
|---|---|
| Exact document retrieval | `What is the project code?` |
| Chart understanding | `What was the Q3 quality score?` |
| Cross-evidence reasoning | `By how many percentage points did Q3 exceed the target?` |
| Refusal behavior | Ask an unrelated question and verify that the assistant reports insufficient indexed information |

---

## Configuration

| Variable | Default | Purpose |
|---|---:|---|
| `VLM_PROVIDER` | `ollama` | Selects `ollama` or `gemini` |
| `OLLAMA_MODEL` | `qwen3-vl:2b-instruct` | Local vision-language model |
| `OLLAMA_BASE_URL` | `http://127.0.0.1:11434` | Ollama API endpoint |
| `GEMINI_MODEL` | `gemini-3.5-flash-lite` | Optional Gemini model |
| `EMBEDDING_MODEL` | `paraphrase-multilingual-MiniLM-L12-v2` | Local multilingual embedding model |
| `CHUNK_SIZE` | `800` | Approximate characters per chunk |
| `CHUNK_OVERLAP` | `120` | Characters shared by adjacent chunks |
| `RETRIEVAL_TOP_K` | `4` | Chunks supplied to the VLM |
| `MAX_VISUAL_PAGES` | `3` | PDF pages visually analyzed per file |
| `MAX_PROMPT_IMAGES` | `2` | Retrieved images supplied with a question |

---

## Current product boundary

This repository demonstrates a functional **single-user, local-first MVP**. It deliberately documents what has not been claimed:

| Included now | Outside the current scope |
|---|---|
| Local and optional cloud VLM providers | Authentication and multi-user isolation |
| Persistent latest-upload FAISS index | Multi-tenant document collections |
| Native text plus generated visual descriptions | Dedicated cross-modal embedding retrieval |
| Filename and PDF-page references | Independently fact-checked citations |
| Configurable visual-page cap | Unlimited visual analysis of very large PDFs |
| Synthetic demonstration documents | Regulated or production patient data |

The boundaries are visible because trustworthy AI engineering includes communicating where a system is reliable—and where additional work is required.

---

<div align="center">

## Built by Zakariae Fanzi

**AI Automation & Document Intelligence Engineer**<br />
Multimodal RAG · AI Agents · OCR · Private AI · LLM Security

<a href="https://www.linkedin.com/in/zakariae-fanzi/">
  <img src="https://img.shields.io/badge/LinkedIn-Connect-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white" alt="LinkedIn" />
</a>
&nbsp;
<a href="https://fanzizakariae.github.io/">
  <img src="https://img.shields.io/badge/Portfolio-Explore-111827?style=for-the-badge&logo=github&logoColor=white" alt="Portfolio" />
</a>
&nbsp;
<a href="mailto:zakariafanzi3@gmail.com">
  <img src="https://img.shields.io/badge/Email-Start_a_conversation-EA4335?style=for-the-badge&logo=gmail&logoColor=white" alt="Email" />
</a>

<br /><br />

<sub>Available for AI engineering opportunities and selected projects involving private knowledge assistants, document intelligence, multimodal retrieval, and reliable workflow automation.</sub>

</div>
