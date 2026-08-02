param(
    [switch]$Dev,
    [switch]$IPhone
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $Root

Write-Host "RPA-Everything Agent bootstrap (Windows)"

$SetupArgs = @()
if ($Dev) { $SetupArgs += "-Dev" }
if ($IPhone) { $SetupArgs += "-IPhone" }
& "$PSScriptRoot\setup.ps1" @SetupArgs

$Python = Join-Path $Root ".venv\Scripts\python.exe"
Write-Host "`n[check] Running safe doctor setup"
& $Python run.py harness/doctor --fix --required-only

Write-Host "`n[demo] Running the no-key lifecycle preview"
& $Python run.py harness/demo

Write-Host "`nBootstrap complete."
Write-Host "A separate model key is optional when a desktop Agent drives MCP/CLI."
Write-Host "Next safe command: $Python run.py harness/clarify -- --goal `"<describe the user's workflow>`""
