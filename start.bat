@echo off
echo ========================================
echo   LedgerLense - Starting Services
echo ========================================
echo.

echo [1/3] Checking Ollama...
curl -s http://localhost:11434/api/tags >nul 2>&1
if %errorlevel% neq 0 (
    echo WARNING: Ollama not running. Start it with: ollama serve
    echo.
)

echo [2/3] Starting FastAPI backend...
start "LedgerLense Backend" cmd /k "uvicorn backend.main:app --reload --port 8000"
timeout /t 3 >nul

echo [3/3] Starting Streamlit frontend...
start "LedgerLense Frontend" cmd /k "streamlit run frontend/app.py"

echo.
echo ========================================
echo   Services started!
echo   Backend: http://localhost:8000
echo   Frontend: http://localhost:8501
echo ========================================
