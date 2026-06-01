# Set webhook environment variables in .env (safe helper)
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root

$envPath = Join-Path $Root ".env"
if (-not (Test-Path $envPath)) {
    Copy-Item ".env.example" ".env" -ErrorAction SilentlyContinue
}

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

$slack = Read-Host "Slack webhook URL (leave blank to skip)"
if ($slack) { Set-Or-AddEnvLine "JARVIS_SLACK_WEBHOOK_URL" $slack }

$whatsapp = Read-Host "WhatsApp webhook URL (leave blank to skip)"
if ($whatsapp) { Set-Or-AddEnvLine "JARVIS_WHATSAPP_WEBHOOK_URL" $whatsapp }

Write-Host "Updated .env. Restart Jarvis: .\run.ps1"
