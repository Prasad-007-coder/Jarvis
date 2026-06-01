# Background: say "jarvis" to open Jarvis (keep this window open or use enable-call-jarvis.ps1)
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root

if (-not (Test-Path ".venv")) {
    python -m venv .venv
    .\.venv\Scripts\pip install -e .
}

function Ensure-Ollama {
    if (-not (Get-Command ollama -ErrorAction SilentlyContinue)) { return }
    $healthy = $false
    try {
        $resp = Invoke-RestMethod -Method Get -Uri "http://127.0.0.1:11434/api/tags" -TimeoutSec 2
        if ($resp) { $healthy = $true }
    } catch {}
    if (-not $healthy) {
        Start-Process -WindowStyle Hidden -FilePath "ollama" -ArgumentList "serve" | Out-Null
        Start-Sleep -Seconds 2
    }
}

Ensure-Ollama
Write-Host "Say 'jarvis' to open Jarvis. Leave this window running." -ForegroundColor Green
.\.venv\Scripts\python.exe -m jarvis.main --wake
