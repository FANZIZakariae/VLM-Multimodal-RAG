# Static portfolio demo

This folder contains a dependency-free, premium interactive presentation of the
working multimodal RAG application. It is designed for GitHub Pages and uses
only HTML, CSS, and JavaScript.

The included invented case answers an everyday question: "Is the damage on my
car covered?" It combines a photo of a dented car door, a car insurance policy
and a repair quote. Visitors can ask what the photo shows, what the policy says,
how much they would pay, or what to do first. The picture in `assets/` was drawn
for this example.

The interface has two presentation tabs:

- **Live demo** — a continuous spatial interface where the CSS-3D knowledge
  core, cinematic processing, indexed conversation, retrieval trail, evidence
  viewer, and command composer share one immersive environment.
- **Architecture** — an interactive graph canvas with animated edges, selectable
  nodes, provider branches, zoom, pan, and a runnable execution trace.

The experience is code-native: its persistent depth layer, three-dimensional
core, animated data routes, pointer and keyboard interactions, responsive
layouts, and reduced-motion mode require no WebGL dependency.

## What is simulated

- Document-processing progress
- Vector-index creation
- Retrieval results and FAISS distances
- Answers to questions about the bundled fictional sample set

The page states this clearly in its persistent disclosure banner and explanation
dialog. It never calls an AI API, reads an uploaded file, or sends data over the
network.

## Preview locally

Open `index.html` directly in a browser, or serve the repository root:

```powershell
python -m http.server 8000
```

Then visit:

```text
http://localhost:8000/demo/
```

## Publish with GitHub Pages

The simplest approach keeps the demo isolated on a `gh-pages` branch:

```powershell
git subtree push --prefix demo origin gh-pages
```

In the GitHub repository, open **Settings → Pages**, choose **Deploy from a
branch**, select `gh-pages` and `/ (root)`, then save.

Alternatively, if the whole repository is published from the `main` branch,
the demo remains available at:

```text
https://YOUR-USERNAME.github.io/YOUR-REPOSITORY/demo/
```

## Portfolio positioning

Suggested repository wording:

> The live link is a transparent static simulation for reliable portfolio
> viewing. The repository contains the fully functional local Streamlit,
> LangChain, FAISS, Ollama/Qwen3-VL, and optional Gemini implementation.

Keep the real runtime folders, model cache, FAISS index, API keys, and private
uploads out of the public repository.
