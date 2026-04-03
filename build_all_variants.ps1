param(
    [string]$Version = "1.1.0"
)

$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$buildScript = Join-Path $root "build_release.ps1"
$releaseRoot = Join-Path $root "dist\release"

if (!(Test-Path $buildScript)) {
    throw "build_release.ps1 not found."
}

$modes = @("internal_beta", "trial_7d", "standard")

foreach ($mode in $modes) {
    powershell -ExecutionPolicy Bypass -File $buildScript -Mode $mode

    $modeDir = Join-Path $releaseRoot $mode
    if (!(Test-Path $modeDir)) {
        throw "Missing release folder: $modeDir"
    }

    $zipName = "SubGen-v$Version-$mode-portable.zip"
    $zipPath = Join-Path $releaseRoot $zipName
    if (Test-Path $zipPath) {
        Remove-Item $zipPath -Force
    }
    Compress-Archive -Path (Join-Path $modeDir "*") -DestinationPath $zipPath -CompressionLevel Optimal
    Write-Host "Packed: $zipPath"
}

Write-Host "All variants built in: $releaseRoot"
