$ErrorActionPreference = "Stop"
. (Join-Path $PSScriptRoot "scripts\workspace-env.ps1")

$venvPython = Join-Path $script:VlmProjectRoot ".venv\Scripts\python.exe"
if (-not (Test-Path -LiteralPath $venvPython)) {
    throw "The local environment is missing. Run .\setup.ps1 first."
}

& $venvPython -m streamlit run (Join-Path $script:VlmProjectRoot "app.py")
