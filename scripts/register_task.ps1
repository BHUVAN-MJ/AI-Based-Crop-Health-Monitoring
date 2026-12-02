$TaskName = "TRCEF_AGMARKNET_Daily_Ingest"
$PythonExe = "C:\Users\Bhuvan M J\AppData\Local\Programs\Python\Python313\python.exe"
$WorkingDir = "C:\Users\Bhuvan M J\OneDrive\Importent\OneDrive\Desktop\AI-Based Crop Helath"
$ScriptPath = Join-Path $WorkingDir "scripts\ingest_official_agmarknet_api.py"

$Action = New-ScheduledTaskAction -Execute $PythonExe -Argument "`"$ScriptPath`"" -WorkingDirectory $WorkingDir
$Trigger = New-ScheduledTaskTrigger -Daily -At "20:00"
$Settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable

# Use S4U (Service for User) logon type so task runs without requiring an active interactive session
$Principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType S4U

Register-ScheduledTask -TaskName $TaskName -Action $Action -Trigger $Trigger -Settings $Settings -Principal $Principal -Description "TRCEF AI Crop Health - Daily AGMARKNET Mandi Price Ingestion at 20:00 IST" -Force

$Registered = Get-ScheduledTask -TaskName $TaskName
$Registered.Principal | Format-List
