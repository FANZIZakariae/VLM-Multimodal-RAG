$ErrorActionPreference = "Stop"
. (Join-Path $PSScriptRoot "scripts\workspace-env.ps1")

$venvPython = Join-Path $script:VlmProjectRoot ".venv\Scripts\python.exe"
if (-not (Test-Path -LiteralPath $venvPython)) {
    # Reuse the machine's existing CUDA-enabled Torch installation. This avoids
    # downloading another large Torch build while keeping new packages local.
    py -3.11 -m venv --system-site-packages (Join-Path $script:VlmProjectRoot ".venv")
}

& $venvPython -m pip install --no-cache-dir -r (Join-Path $script:VlmProjectRoot "requirements.txt")
if ($LASTEXITCODE -ne 0) {
    exit $LASTEXITCODE
}

& $venvPython (Join-Path $script:VlmProjectRoot "scripts\cache_embedding.py")
if ($LASTEXITCODE -ne 0) {
    exit $LASTEXITCODE
}

Write-Output "Setup complete. All generated files and caches are inside:"
Write-Output $script:VlmProjectRoot
