@echo off
cd /d "%~dp0"
echo ==========================================
echo Starting HourJournal in Debug Console Mode
echo ==========================================
"C:\Users\Agastya\AppData\Local\Programs\Python\Python312\python.exe" app.py
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo HourJournal stopped with code %ERRORLEVEL%. Check crash.log for details.
    pause
)
