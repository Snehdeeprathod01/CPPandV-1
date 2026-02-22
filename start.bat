@echo off
echo ========================================
echo CrimeWatch AI - Application Startup
echo ========================================
echo.


REM Check if MongoDB is running
echo [1/4] Checking MongoDB...
mongosh --eval "db.adminCommand('ping')" --quiet >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] MongoDB is not running!
    echo.
    echo Please install and start MongoDB:
    echo   1. Download from: https://www.mongodb.com/try/download/community
    echo   2. Or install via: choco install mongodb
    echo   3. Start service: net start MongoDB
    echo.
    echo Alternative: Run MongoDB in Docker:
    echo   docker run -d -p 27017:27017 --name mongodb mongo:latest
    echo.
    pause
    exit /b 1
)
echo [OK] MongoDB is running
echo.


REM Check Python virtual environment
echo [2/4] Checking Python environment...
if not exist "backend\venv\Scripts\activate.bat" (
    echo [SETUP] Creating Python virtual environment...
    cd backend
    python -m venv venv
    call venv\Scripts\activate
    pip install -r requirements.txt
    cd ..
)
echo [OK] Python environment ready
echo.

REM Check Node modules
echo [3/4] Checking Node.js dependencies...
if not exist "frontend\node_modules" (
    echo [SETUP] Installing frontend dependencies...
    cd frontend
    call npm install
    cd ..
)
echo [OK] Node.js dependencies ready
echo.

REM Start servers
echo [4/4] Starting servers...
echo.
echo Starting Backend (FastAPI on port 8000)...
start "CrimeWatch Backend" cmd /k "cd backend && venv\Scripts\activate && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"

timeout /t 3 /nobreak >nul

echo Starting Frontend (Vite on port 5173)...
start "CrimeWatch Frontend" cmd /k "cd frontend && npm run dev"

echo.
echo ========================================
echo Application Started Successfully!
echo ========================================
echo.
echo Frontend: http://localhost:5173
echo Backend API: http://localhost:8000
echo API Docs: http://localhost:8000/docs
echo.
echo Press Ctrl+C in each terminal window to stop the servers.
echo.
pause
