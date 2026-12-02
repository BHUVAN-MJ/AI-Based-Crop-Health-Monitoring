@echo off
title TRCEF Mobile Access Launcher
echo ===================================================================
echo   TRCEF AI Smart Crop Health - Mobile Access Launcher
echo ===================================================================
echo.
echo [Option 1 - Local Wi-Fi]
echo   1. Connect your mobile phone to the same Wi-Fi as your PC.
echo   2. Open Chrome or Safari on your phone and enter:
echo      http://10.171.77.137:5000
echo   (Do NOT use localhost or 127.0.0.1 on your phone!)
echo.
echo   Note: If your phone says "Site can't be reached", right-click
echo   'fix_firewall.bat' and select 'Run as Administrator'.
echo.
echo -------------------------------------------------------------------
echo [Option 2 - Secure HTTPS Tunnel (RECOMMENDED FOR CAMERA & GPS)]
echo   Starting secure Cloudflare tunnel for your phone...
echo   Wait a few seconds for the https://....trycloudflare.com link below!
echo ===================================================================
echo.
npx -y cloudflared tunnel --url http://127.0.0.1:5000
pause
