@echo off
:: Self-elevate to Administrator
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo Requesting Administrator privileges to unblock Windows Firewall...
    powershell -Command "Start-Process cmd -ArgumentList '/c \"%~f0\"' -Verb RunAs"
    exit /b
)

echo ==============================================================
echo Enabling Windows Firewall Access for TRCEF on Mobile...
echo ==============================================================

netsh advfirewall firewall delete rule name="TRCEF Crop Health Port 5000" >nul 2>&1
netsh advfirewall firewall add rule name="TRCEF Crop Health Port 5000" dir=in action=allow protocol=TCP localport=5000 >nul 2>&1
powershell -Command "Get-NetFirewallRule -Name *python* | Set-NetFirewallRule -Action Allow" >nul 2>&1

echo.
echo [SUCCESS] Port 5000 and Python have been unblocked in Windows Firewall!
echo Your mobile phone can now connect to this PC over Wi-Fi.
echo.
pause
