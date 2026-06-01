# Run Jarvis in the system tray (background, no console window)
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root

function Ensure-Ollama {
    if (-not (Get-Command ollama -ErrorAction SilentlyContinue)) {
        Write-Host "Ollama CLI not found. Install from https://ollama.com/download" -ForegroundColor Yellow
        return
    }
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

if (-not (Test-Path ".venv")) {
    python -m venv .venv
    .\.venv\Scripts\pip install -e .
}

Ensure-Ollama
.\.venv\Scripts\pythonw.exe -m jarvis.main --tray
