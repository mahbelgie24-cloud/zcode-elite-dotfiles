#Requires -Version 5.1
<#
.SYNOPSIS
    Restores a ZCode config backup created by install.ps1.

.PARAMETER BackupDir
    Backup directory to restore. Defaults to the newest %USERPROFILE%\.zcode-backup-*.

.PARAMETER TargetDir
    ZCode config directory. Defaults to %USERPROFILE%\.zcode.
#>
[CmdletBinding()]
param(
    [string]$BackupDir = '',
    [string]$TargetDir = (Join-Path $env:USERPROFILE '.zcode')
)

$ErrorActionPreference = 'Stop'

if (-not $BackupDir) {
    $latest = Get-ChildItem -Path $env:USERPROFILE -Directory -Filter '.zcode-backup-*' -ErrorAction SilentlyContinue |
        Sort-Object Name -Descending | Select-Object -First 1
    if (-not $latest) { throw "No .zcode-backup-* directory found under $env:USERPROFILE" }
    $BackupDir = $latest.FullName
}
if (-not (Test-Path $BackupDir)) { throw "Backup directory not found: $BackupDir" }

$running = Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.ProcessName -match '^zcode' }
if ($running) {
    Write-Host "ZCode is running. Close it completely and re-run." -ForegroundColor Red
    exit 1
}

Write-Host "Restoring from $BackupDir into $TargetDir" -ForegroundColor Cyan
New-Item -ItemType Directory -Path $TargetDir -Force | Out-Null
foreach ($entry in Get-ChildItem -Path $BackupDir -Force) {
    $dest = Join-Path $TargetDir $entry.Name
    if ($entry.PSIsContainer) {
        Copy-Item -Path (Join-Path $entry.FullName '*') -Destination $dest -Recurse -Force
    } else {
        Copy-Item -Path $entry.FullName -Destination $dest -Force
    }
    Write-Host "    restored $($entry.Name)"
}

Write-Host ""
Write-Host "Restored. Files that did not exist in the backup (e.g. newly added skills or hooks) were left in place;" -ForegroundColor Yellow
Write-Host "delete them manually if you want a clean ZCode state." -ForegroundColor Yellow
