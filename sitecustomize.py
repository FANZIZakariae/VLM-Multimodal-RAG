"""Keep caches and temporary files inside this workspace.

Python imports ``sitecustomize`` automatically when this repository is on
``sys.path``. This is intentionally dependency-free so it also applies to pip,
pytest, Streamlit, Hugging Face, and model downloads.
"""

from __future__ import annotations

import os
from pathlib import Path


WORKSPACE_ROOT = Path(__file__).resolve().parent
DATA_ROOT = WORKSPACE_ROOT / "data"

LOCAL_PATHS = {
    "TMP": DATA_ROOT / "tmp",
    "TEMP": DATA_ROOT / "tmp",
    "TMPDIR": DATA_ROOT / "tmp",
    "PIP_CACHE_DIR": DATA_ROOT / "model_cache" / "pip",
    "HF_HOME": DATA_ROOT / "model_cache" / "huggingface",
    "HUGGINGFACE_HUB_CACHE": DATA_ROOT / "model_cache" / "huggingface" / "hub",
    "SENTENCE_TRANSFORMERS_HOME": DATA_ROOT / "model_cache" / "sentence_transformers",
    "TORCH_HOME": DATA_ROOT / "model_cache" / "torch",
    "XDG_CACHE_HOME": DATA_ROOT / "model_cache",
    "XDG_CONFIG_HOME": DATA_ROOT / "config",
    "MPLCONFIGDIR": DATA_ROOT / "model_cache" / "matplotlib",
}

for variable, directory in LOCAL_PATHS.items():
    directory.mkdir(parents=True, exist_ok=True)
    os.environ[variable] = str(directory)

# Avoid parallel tokenizer warnings and keep analytics disabled.
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
os.environ.setdefault("STREAMLIT_BROWSER_GATHER_USAGE_STATS", "false")

