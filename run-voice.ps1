# Jarvis with voice-first mode (wake word optional via .env)
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root
& "$Root\run.ps1" --mode voice @args
