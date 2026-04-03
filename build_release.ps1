param(
    [ValidateSet("internal_beta", "trial_7d", "standard")]
    [string]$Mode = "standard"
)

$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$releaseDir = Join-Path $root "dist\\release\\$Mode"

if (Test-Path $releaseDir) {
    Remove-Item $releaseDir -Recurse -Force
}

New-Item -ItemType Directory -Path $releaseDir | Out-Null

$files = @(
    "dist\\SubGen.exe",
    "dist\\COMMERCIAL_READINESS.md",
    "dist\\THIRD_PARTY_NOTICES.md",
    "dist\\RELEASE_CHECKLIST.md",
    "dist\\EULA_TEMPLATE.md",
    "dist\\PRIVACY_POLICY_TEMPLATE.md",
    "ACTIVATION_GUIDE.md",
    "LICENSE_SECRET_SETUP.md",
    "GUI_REGRESSION_CHECKLIST.md"
)

foreach ($file in $files) {
    $source = Join-Path $root $file
    if (Test-Path $source) {
        Copy-Item $source $releaseDir -Force
    }
}

$launcher = @"
@echo off
set SUBGEN_RELEASE_MODE=$Mode
start "" "%~dp0SubGen.exe"
"@
$launcherPath = Join-Path $releaseDir "Start_SubGen.bat"
Set-Content -Path $launcherPath -Value $launcher -Encoding ascii

Write-Host "Release folder prepared at: $releaseDir (mode=$Mode)"
