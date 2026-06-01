# Turn on always-listen voice mode (no need to type "voice" each time)
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root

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

Set-Or-AddEnvLine "JARVIS_ALWAYS_LISTEN" "true"
Set-Or-AddEnvLine "JARVIS_WAKE_WORD" "none"

Write-Host "Always-on voice enabled." -ForegroundColor Green
Write-Host "- Restart: .\run.ps1"
Write-Host "- Speak your command when you see Listening..."
Write-Host "- Or type: text:  then type at keyboard"
Write-Host ""
Write-Host "Pure voice loop: .\run.ps1 --mode voice"
