@echo off
:: =========================================================
:: run.bat — Launcher for Cyclic Triaxial Simulation
:: Automatically uses the project's virtual environment
:: =========================================================
echo.
cd /d "%~dp0"
echo  Activating virtual environment...
if exist "env\Scripts\activate.bat" (
    call "env\Scripts\activate.bat"
) else (
    echo  [!] Virtual environment not found, continuing without activation.
)
echo.

:MENU
echo Select Execution Mode:
echo [1] PFC3D Engine (Requires License)
echo [2] Web Interface (Flask) + React Dashboard
set /p choice="Enter choice (1 or 2): "

if "%choice%"=="1" goto PFC3D
if "%choice%"=="2" goto WEB
echo Invalid choice.
echo.
goto MENU

:PFC3D
echo.
echo Running PFC3D Simulation...
python "%~dp0main.py" --pfc3d
goto END

:WEB
echo.
echo Starting Web Interface Backend (Flask)...
start "Flask Backend CMD" cmd /k "call env\Scripts\activate.bat && python app.py"

echo Starting React Frontend...
start "React Frontend CMD" cmd /k "cd frontend && npm run dev"

timeout /t 5 /nobreak >nul
start http://localhost:5173
goto END

:END
echo.
pause
