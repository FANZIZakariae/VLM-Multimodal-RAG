$ErrorActionPreference = "Stop"

$script:VlmProjectRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$script:VlmDataRoot = Join-Path $script:VlmProjectRoot "data"
$script:VlmTempRoot = Join-Path $script:VlmDataRoot "tmp"
$script:VlmCacheRoot = Join-Path $script:VlmDataRoot "model_cache"

$directories = @(
    $script:VlmTempRoot,
    $script:VlmCacheRoot,
    (Join-Path $script:VlmCacheRoot "pip"),
    (Join-Path $script:VlmCacheRoot "huggingface"),
    (Join-Path $script:VlmCacheRoot "sentence_transformers"),
    (Join-Path $script:VlmCacheRoot "torch"),
    (Join-Path $script:VlmCacheRoot "matplotlib"),
    (Join-Path $script:VlmDataRoot "config")
)

foreach ($directory in $directories) {
    New-Item -ItemType Directory -Force -Path $directory | Out-Null
}

$env:TEMP = $script:VlmTempRoot
$env:TMP = $script:VlmTempRoot
$env:TMPDIR = $script:VlmTempRoot
$env:PIP_CACHE_DIR = Join-Path $script:VlmCacheRoot "pip"
$env:HF_HOME = Join-Path $script:VlmCacheRoot "huggingface"
$env:HUGGINGFACE_HUB_CACHE = Join-Path $env:HF_HOME "hub"
$env:SENTENCE_TRANSFORMERS_HOME = Join-Path $script:VlmCacheRoot "sentence_transformers"
$env:TORCH_HOME = Join-Path $script:VlmCacheRoot "torch"
$env:XDG_CACHE_HOME = $script:VlmCacheRoot
$env:XDG_CONFIG_HOME = Join-Path $script:VlmDataRoot "config"
$env:MPLCONFIGDIR = Join-Path $script:VlmCacheRoot "matplotlib"
$env:TOKENIZERS_PARALLELISM = "false"
$env:HF_HUB_DISABLE_TELEMETRY = "1"
$env:STREAMLIT_BROWSER_GATHER_USAGE_STATS = "false"

