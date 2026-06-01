# Quick microphone + Windows speech test for Jarvis
Write-Host "Testing Windows Speech (10 sec - speak now)..." -ForegroundColor Cyan
& "$PSScriptRoot\scripts\listen-once.ps1" -TimeoutSeconds 10
if ($LASTEXITCODE -ne 0 -and -not $?) {
    Write-Host "No speech detected or speech failed." -ForegroundColor Yellow
    Write-Host "Check: Settings > Privacy > Microphone > allow desktop apps"
    exit 1
}
Write-Host "Speech test OK." -ForegroundColor Green
