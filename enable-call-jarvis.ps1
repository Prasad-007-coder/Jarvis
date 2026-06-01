# Say "jarvis" anytime to open Jarvis (starts wake listener at login)
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root

if (-not (Test-Path ".venv")) {
    Write-Host "Run .\run.ps1 once first to create .venv"
    exit 1
}

$envPath = Join-Path $Root ".env"
if (-not (Test-Path $envPath)) { Copy-Item ".env.example" ".env" }

function Set-Or-AddEnvLine {
    param([string]$Key, [string]$Value)
    $content = Get-Content $envPath -Raw
    $pattern = "(?m)^$Key=.*$"
    $newLine = "$Key=$Value"
    if ($content -match $pattern) {
        $content = [regex]::Replace($content, $pattern, $newLine)
    } else {
        if (-not $content.EndsWith("`n")) { $content += "`n" }
        $content += "$newLine`n"
    }
    Set-Content -Path $envPath -Value $content
}

Set-Or-AddEnvLine "JARVIS_LAUNCH_WAKE_WORD" "jarvis"
Set-Or-AddEnvLine "JARVIS_WAKE_START_TRAY" "true"

.\.venv\Scripts\python.exe -m jarvis.main --install-wake-startup

Write-Host ""
Write-Host "Done. After reboot or next login:" -ForegroundColor Green
Write-Host "  1. Wake listener runs in background"
Write-Host "  2. Say 'jarvis' to open Jarvis voice window"
Write-Host ""
Write-Host "Start wake listener now (this session):" -ForegroundColor Cyan
Write-Host "  .\run-wake.ps1"
