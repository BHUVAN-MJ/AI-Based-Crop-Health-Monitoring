@echo off
echo ===================================================================
echo   TRCEF - Configure Windows Daily AGMARKNET Ingestion Task (8 PM IST)
echo ===================================================================
echo.

set TASK_NAME=TRCEF_AGMARKNET_Daily_Ingest
set SCRIPT_PATH=%~dp0ingest_official_agmarknet_api.py

echo Registering daily Windows Scheduled Task '%TASK_NAME%'...
echo Task will trigger every day at 20:00 (8:00 PM IST).
echo Script to run: %SCRIPT_PATH%
echo.

schtasks /create /tn "%TASK_NAME%" /tr "python \"%SCRIPT_PATH%\"" /sc daily /st 20:00 /f

if %ERRORLEVEL% EQU 0 (
    echo.
    echo [SUCCESS] Daily ingestion task registered successfully!
    echo It will execute automatically every night at 8:00 PM IST.
) else (
    echo.
    echo [NOTE] If registration requires admin rights, right-click this .bat and select 'Run as Administrator'.
)
echo.
pause

