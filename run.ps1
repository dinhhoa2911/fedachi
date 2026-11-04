$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    $petPython = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
    if (-not (Test-Path -LiteralPath $petPython)) {
        python -m venv .venv
        if ($LASTEXITCODE -ne 0) { throw 'Cannot create Python environment.' }
    }
    & $petPython -c 'import importlib.util, sys; sys.exit(0 if importlib.util.find_spec("PySide6") else 1)'
    if ($LASTEXITCODE -ne 0) {
        & $petPython -m pip install -e .
        if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed. Check internet access.' }
    }
    $env:PYTHONPATH = Join-Path $PSScriptRoot 'src'
    & $petPython -m pet_app.main @args
} finally {
    Pop-Location
}
