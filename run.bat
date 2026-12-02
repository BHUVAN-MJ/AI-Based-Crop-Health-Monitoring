@echo off
echo ===================================================================
echo   Starting TRCEF AI Crop Health & Market Intelligence Platform
echo ===================================================================
echo.
echo   [On Your PC Browser]  : http://127.0.0.1:5000
echo   [On Your Mobile Phone]: http://10.171.77.137:5000
echo.
echo   * IMPORTANT: Do NOT copy '127.0.0.1' or 'localhost' to your phone!
echo     Your phone must use: http://10.171.77.137:5000 (same Wi-Fi).
echo.
echo   * For Mobile Camera (HTTPS): Run 'run_mobile.bat' in a new window.
echo   * If phone cannot reach: Right-click 'fix_firewall.bat' -> Run as admin.
echo ===================================================================
echo.
python app.py
pause

