# SPDX-License-Identifier: GPL-3.0-or-later
param(
    [string]$Version = '1.0.0'
)
$ErrorActionPreference = 'Stop'

$repo = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$stageDir = Join-Path $repo "releases\_stage_FourthEraLedger-$Version"
$zipPath = Join-Path $repo "releases\FourthEraLedger-$Version.zip"

$esp = Join-Path $repo "dist\FourthEraLedger.esp"
$llIni = Join-Path $repo "skypatcher\leveledList\FourthEraLedger\FourthEraLedger.esp.ini"
$contIni = Join-Path $repo "skypatcher\container\FourthEraLedger\FourthEraLedger.esp.ini"
$readme = Join-Path $repo "README.md"
$license = Join-Path $repo "LICENSE"

foreach ($f in $esp, $llIni, $contIni, $readme, $license) {
    if (!(Test-Path -LiteralPath $f)) {
        throw "[FourthEraLedger] Missing artifact: $f"
    }
}

if (Test-Path -LiteralPath $stageDir) { Remove-Item -LiteralPath $stageDir -Recurse -Force }
if (Test-Path -LiteralPath $zipPath) { Remove-Item -LiteralPath $zipPath -Force }

$llDest = Join-Path $stageDir "SKSE\Plugins\SkyPatcher\leveledList\FourthEraLedger"
$contDest = Join-Path $stageDir "SKSE\Plugins\SkyPatcher\container\FourthEraLedger"
New-Item -ItemType Directory -Force -Path $llDest, $contDest | Out-Null

Copy-Item -LiteralPath $esp -Destination $stageDir -Force
Copy-Item -LiteralPath $llIni -Destination $llDest -Force
Copy-Item -LiteralPath $contIni -Destination $contDest -Force
Copy-Item -LiteralPath $readme -Destination $stageDir -Force
Copy-Item -LiteralPath $license -Destination $stageDir -Force

Add-Type -AssemblyName System.IO.Compression.FileSystem
[System.IO.Compression.ZipFile]::CreateFromDirectory($stageDir, $zipPath, [System.IO.Compression.CompressionLevel]::Optimal, $false)
Remove-Item -LiteralPath $stageDir -Recurse -Force

Write-Host "[FourthEraLedger] Packaged: $zipPath"
