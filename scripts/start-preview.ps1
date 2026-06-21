param(
    [int]$Port = 8000
)

$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
Write-Host "CareerPilot preview: http://127.0.0.1:$Port" -ForegroundColor Green
Write-Host "Press Ctrl+C to stop." -ForegroundColor DarkGray
python -m career_pilot.preview --port $Port
