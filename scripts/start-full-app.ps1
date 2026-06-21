param(
    [int]$Port = 8000
)

$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

if (-not (Test-Path ".venv")) {
    Write-Host "Creating Python environment..." -ForegroundColor Cyan
    py -3.13 -m venv .venv
}

& .\.venv\Scripts\python.exe -m pip install -e ".[dev]"
& .\.venv\Scripts\python.exe -m uvicorn career_pilot.main:app --host 127.0.0.1 --port $Port --reload
