# Grant Jarvis full PC access (all drives + relaxed shell limits)
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root

$envPath = Join-Path $Root ".env"
if (-not (Test-Path $envPath)) {
    Copy-Item ".env.example" ".env"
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

Set-Or-AddEnvLine "JARVIS_FULL_ACCESS" "true"
Set-Or-AddEnvLine "JARVIS_ALLOWED_PATHS" "C:\Users\PRASAD"

Write-Host ""
Write-Host "FULL ACCESS enabled for Jarvis." -ForegroundColor Green
Write-Host "- All drive letters (C:\, D:\, ...) are allowed for files"
Write-Host "- Shell: most commands allowed; only disk-wipe patterns blocked"
Write-Host "- Restart Jarvis: .\run.ps1"
Write-Host ""
Write-Host "To turn off: set JARVIS_FULL_ACCESS=false in .env" -ForegroundColor Yellow
