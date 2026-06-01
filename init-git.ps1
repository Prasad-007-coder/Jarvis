# Initialize git for the jarvis project (requires Git for Windows)
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root

$git = $null
if (Get-Command git -ErrorAction SilentlyContinue) { $git = "git" }
elseif (Test-Path "${env:ProgramFiles}\Git\cmd\git.exe") {
    $git = "${env:ProgramFiles}\Git\cmd\git.exe"
}

if (-not $git) {
    Write-Host "Install Git: https://git-scm.com/download/win"
    Write-Host "Then restart PowerShell and run this script again."
    exit 1
}

& $git init
& $git add -A
& $git status -sb
Write-Host "Done. Jarvis can now run git status in this folder."
