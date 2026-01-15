Write-Host "Activating virtual environment..."
. "$PSScriptRoot\.venv\Scripts\Activate.ps1"

Write-Host "Starting uvicorn..."
& python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
