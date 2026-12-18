$ErrorActionPreference = "Stop"
Start-Process -NoNewWindow -FilePath "python" -ArgumentList "-m", "uvicorn", "src.api.server:app", "--port", "8000"
Start-Process -NoNewWindow -FilePath "npm" -ArgumentList "run", "dev" -WorkingDirectory "frontend"
Write-Host "SynapseOS Demo UI running at http://localhost:3000 (FastAPI on http://127.0.0.1:8000)"
