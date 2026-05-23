# Cultivex — Start Backend
Write-Host "Starting Cultivex Backend..." -ForegroundColor Green
Set-Location "$PSScriptRoot\backend"

if (-not (Test-Path ".venv")) {
    Write-Host "Creating virtual environment..." -ForegroundColor Yellow
    python -m venv .venv
}

Write-Host "Activating venv and installing dependencies..." -ForegroundColor Yellow
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt --quiet

Write-Host "Starting FastAPI server on http://localhost:8000" -ForegroundColor Green
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
