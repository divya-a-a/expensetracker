@echo off
setlocal
title SpendSmart Launcher

set "ROOT_DIR=%~dp0"
set "BACKEND_DIR=%ROOT_DIR%backend"
set "FRONTEND_DIR=%ROOT_DIR%frontend"

echo ============================================
echo   SpendSmart - One-Click Launcher
echo ============================================
echo.

if not exist "%BACKEND_DIR%\.venv\Scripts\python.exe" (
    echo [ERROR] Python virtual environment not found at "%BACKEND_DIR%\.venv".
    echo Please run backend setup first.
    pause
    exit /b 1
)

if not exist "%FRONTEND_DIR%\node_modules" (
    echo [ERROR] Frontend dependencies not found at "%FRONTEND_DIR%\node_modules".
    echo Please run "npm.cmd install" inside the frontend folder first.
    pause
    exit /b 1
)

echo [1/3] Starting Flask Backend API (http://127.0.0.1:5000)...
start "SpendSmart Backend" cmd /k "cd /d "%BACKEND_DIR%" && .venv\Scripts\python.exe app.py"

echo [2/3] Starting React Frontend (http://localhost:5173)...
start "SpendSmart Frontend" cmd /k "cd /d "%FRONTEND_DIR%" && npm.cmd run dev"

echo [3/3] Waiting for servers to initialize...
timeout /t 4 /nobreak >nul

echo Opening SpendSmart in your default browser...
start "" "http://localhost:5173"

echo.
echo SpendSmart is running!
echo Close the Backend and Frontend terminal windows when you want to stop the app.
timeout /t 3 /nobreak >nul
endlocal
