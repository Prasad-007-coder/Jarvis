# Voice on Python 3.14: uses Windows Speech (no PyAudio). This script is optional.
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root

$py = ".\.venv\Scripts\python.exe"
if (-not (Test-Path $py)) {
    Write-Host "Run .\run.ps1 first to create the virtual environment."
    exit 1
}

& $py -c "from jarvis.voice.availability import voice_input_available; exit(0 if voice_input_available() else 1)"
if ($LASTEXITCODE -eq 0) {
    Write-Host "Voice is ready (Windows Speech API). Run .\run.ps1 and type: voice"
} else {
    Write-Host "Enable speech in Windows Settings, then try again."
}
