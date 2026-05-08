@echo off
setlocal

echo ========================================
echo   CrimeWatch AI - Application Startup
echo ========================================
echo.

:: ─── Resolve project root ───────────────────────────────────────────────────
set "ROOT=%~dp0"
:: Remove trailing backslash
if "%ROOT:~-1%"=="\" set "ROOT=%ROOT:~0,-1%"

:: ─── [1/4] Check / Start MongoDB ────────────────────────────────────────────
echo [1/4] Checking MongoDB...

:: Use netstat to see if port 27017 is listening
netstat -an | findstr /C:"127.0.0.1:27017" | findstr /C:"LISTENING" >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] MongoDB is already running on port 27017
) else (
    echo [INFO] MongoDB not detected on 27017 - attempting to start...

    :: Try the default MongoDB 8.x install location
    set "MONGOD_BIN=C:\Program Files\MongoDB\Server\8.2\bin\mongod.exe"
    if not exist "%MONGOD_BIN%" (
        :: Fall back to 7.x, 6.x
        for %%V in (7.0 6.0 5.0) do (
            if exist "C:\Program Files\MongoDB\Server\%%V\bin\mongod.exe" (
                set "MONGOD_BIN=C:\Program Files\MongoDB\Server\%%V\bin\mongod.exe"
            )
        )
    )

    if exist "%MONGOD_BIN%" (
        echo [INFO] Starting mongod from: %MONGOD_BIN%
        start "MongoDB" "%MONGOD_BIN%" --dbpath "%USERPROFILE%\mongodb-data" --logpath "%USERPROFILE%\mongodb-data\mongod.log" --logappend
        echo [INFO] Waiting 5 seconds for MongoDB to start...
        timeout /t 5 /nobreak >nul

        :: Verify it came up
        netstat -an | findstr /C:"127.0.0.1:27017" | findstr /C:"LISTENING" >nul 2>&1
        if %errorlevel% neq 0 (
            echo [WARNING] Could not confirm MongoDB started. The backend will retry on its own.
        ) else (
            echo [OK] MongoDB started successfully
        )
    ) else (
        echo [WARNING] mongod.exe not found. Please start MongoDB manually.
        echo   Download: https://www.mongodb.com/try/download/community
        echo   Or run:   net start MongoDB
        echo.
        echo Continuing anyway - the backend will report a DB error if MongoDB is missing.
    )
)
echo.

:: ─── [2/4] Python virtual environment ───────────────────────────────────────
echo [2/4] Checking Python environment...
if not exist "%ROOT%\backend\venv\Scripts\uvicorn.exe" (
    echo [SETUP] Creating Python virtual environment...
    pushd "%ROOT%\backend"
    py -m venv venv
    call venv\Scripts\activate.bat
    pip install -r requirements.txt
    popd
    echo [OK] Python environment created and dependencies installed
) else (
    echo [OK] Python environment ready
)
echo.

:: ─── [3/4] Node.js dependencies ─────────────────────────────────────────────
echo [3/4] Checking Node.js dependencies...
if not exist "%ROOT%\frontend\node_modules" (
    echo [SETUP] Installing frontend dependencies...
    pushd "%ROOT%\frontend"
    call npm install
    popd
    echo [OK] Node.js dependencies installed
) else (
    echo [OK] Node.js dependencies ready
)
echo.

:: ─── [4/4] Start servers ─────────────────────────────────────────────────────
echo [4/4] Starting servers...
echo.

echo Starting Backend  (FastAPI on http://localhost:8000)...
start "CrimeWatch Backend" cmd /k "cd /d "%ROOT%\backend" && call venv\Scripts\activate.bat && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"

timeout /t 3 /nobreak >nul

echo Starting Frontend (Vite   on http://localhost:5173)...
start "CrimeWatch Frontend" cmd /k "cd /d "%ROOT%\frontend" && npm run dev"

echo.
echo ========================================
echo   Application Started Successfully!
echo ========================================
echo.
echo   Frontend  : http://localhost:5173
echo   Backend   : http://localhost:8000
echo   API Docs  : http://localhost:8000/docs
echo.
echo   Press Ctrl+C in each window to stop.
echo.
endlocal
pause
