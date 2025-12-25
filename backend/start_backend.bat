@echo off
REM Use Python 3.12 to run the backend (already has all packages installed)
echo Starting AI Job Matching Backend with Python 3.12...
echo.

REM Try to find Python 3.12
where python3.12 >nul 2>&1
if %errorlevel% equ 0 (
    echo Found python3.12
    python3.12 -u -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
) else (
    REM Try common Python 3.12 installation paths
    if exist "C:\Users\Bhuvanesh Hari\AppData\Local\Programs\Python\Python312\python.exe" (
        echo Using Python 3.12 from AppData
        "C:\Users\Bhuvanesh Hari\AppData\Local\Programs\Python\Python312\python.exe" -u -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
    ) else if exist "C:\Python312\python.exe" (
        echo Using Python 3.12 from C:\Python312
        "C:\Python312\python.exe" -u -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
    ) else (
        echo ERROR: Python 3.12 not found!
        echo Please run: py -3.12 -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
        pause
    )
)
