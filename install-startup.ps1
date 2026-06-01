# Enable Jarvis tray at Windows login
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root
.\.venv\Scripts\python.exe -m jarvis.main --install-startup
Write-Host "Done. Jarvis will start in the tray when you log in."
