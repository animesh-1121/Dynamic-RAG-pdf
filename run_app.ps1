# Startup script for VeriRAG project

Write-Host "Starting VeriRAG System..." -ForegroundColor Cyan

# Check if Python environment is set up
if (-not (Get-Command "python" -ErrorAction SilentlyContinue)) {
    Write-Error "Python is not installed or not in PATH."
    exit
}

# Start Backend
Write-Host "Starting Backend Server (FastAPI)..." -ForegroundColor Green
$backendProcess = Start-Process -FilePath "python" -ArgumentList "-m uvicorn server:app --host 127.0.0.1 --port 8000" -PassThru -NoNewWindow
Write-Host "Backend started with PID: $($backendProcess.Id)"

# Start Frontend
Write-Host "Starting Frontend (Vite)..." -ForegroundColor Green
Set-Location frontend
if (-not (Get-Command "npm" -ErrorAction SilentlyContinue)) {
    Write-Error "NPM is not installed."
    Stop-Process -Id $backendProcess.Id
    exit
}
npm install # Ensure dependencies are installed
$frontendProcess = Start-Process -FilePath "npm" -ArgumentList "run dev" -PassThru -NoNewWindow
Write-Host "Frontend started with PID: $($frontendProcess.Id)"

Write-Host "
==============================================
   SYSTEM RUNNING
==============================================
Frontend: http://localhost:5173
Backend:  http://localhost:8000/docs
==============================================
" -ForegroundColor Yellow

# Wait for user to exit
Read-Host "Press Enter to stop servers and exit..."

Stop-Process -Id $backendProcess.Id -ErrorAction SilentlyContinue
Stop-Process -Id $frontendProcess.Id -ErrorAction SilentlyContinue
Write-Host "Stopped."
