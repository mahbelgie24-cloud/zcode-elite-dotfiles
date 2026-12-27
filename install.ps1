#Requires -Version 5.1
<#
.SYNOPSIS
    Installs the ZCode "Elite Mode" environment on Windows 11.

.DESCRIPTION
    Copies global behavior (AGENTS.md), subagents, commands, skills and hooks
    into %USERPROFILE%\.zcode, then MERGES the Windows-adapted templates for
    MCP servers, hooks and settings. Existing account/login state is preserved.

.PARAMETER TargetDir
    ZCode config directory. Defaults to %USERPROFILE%\.zcode.

.PARAMETER Force
    Continue even if a ZCode process is running.

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File .\install.ps1
#>
[CmdletBinding()]
param(
    [string]$TargetDir = (Join-Path $env:USERPROFILE '.zcode'),
    [switch]$Force
)

$ErrorActionPreference = 'Stop'
$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$SourceDir = Join-Path $RepoRoot 'zcode'
$TemplatesDir = Join-Path $RepoRoot 'templates'
$ApplyScript = Join-Path $RepoRoot 'scripts\apply.py'

function Write-Step([string]$Message) { Write-Host "`n==> $Message" -ForegroundColor Cyan }
function Write-Ok([string]$Message)   { Write-Host "    [ok] $Message" -ForegroundColor Green }
function Write-Warn2([string]$Message){ Write-Host "    [warn] $Message" -ForegroundColor Yellow }

if (-not (Test-Path (Join-Path $SourceDir 'AGENTS.md'))) {
    throw "Run this script from inside the zcode-elite-dotfiles repository (missing zcode\AGENTS.md)."
}

# 1) ZCode must be closed so it does not overwrite our config on exit.
$running = Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.ProcessName -match '^zcode' }
if ($running -and -not $Force) {
    Write-Host "ZCode is currently running. Close it completely (including the tray icon) and re-run," -ForegroundColor Red
    Write-Host "or pass -Force to install anyway." -ForegroundColor Red
    exit 1
}

# 2) Python is required: the elite-guard hooks are fail-closed and need Python 3.
$pyExe = $null
$pyPrefix = ''
$candidates = @(
    @{ Exe = 'python'; Prefix = '' },
    @{ Exe = 'py';     Prefix = '-3' }
)
foreach ($candidate in $candidates) {
    if (-not (Get-Command $candidate.Exe -ErrorAction SilentlyContinue)) { continue }
    $probe = @()
    if ($candidate.Prefix) { $probe += $candidate.Prefix }
    $probe += '--version'
    try {
        $output = & $candidate.Exe @probe 2>&1 | Out-String
        if ($LASTEXITCODE -eq 0 -and $output -match 'Python 3') {
            $pyExe = $candidate.Exe
            $pyPrefix = $candidate.Prefix
            break
        }
    } catch { }
}
if (-not $pyExe) {
    Write-Host "Python 3 was not found." -ForegroundColor Red
    Write-Host "Install it (free) and re-run this script:"
    Write-Host "    winget install -e --id Python.Python.3.12"
    Write-Host "The hooks are fail-closed: without Python, ZCode's Bash tool would be blocked."
    exit 1
}
Write-Ok "Python found: $pyExe $pyPrefix"

if (-not (Get-Command npx -ErrorAction SilentlyContinue)) {
    Write-Warn2 "Node.js/npx not found. The MCP servers (context7, memory, playwright) will not start"
    Write-Warn2 "until Node.js LTS is installed:  winget install -e --id OpenJS.NodeJS.LTS"
}

# 3) Back up anything that already exists (never touch credentials or projects).
$backupDir = ''
if (Test-Path $TargetDir) {
    $stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
    $backupDir = Join-Path $env:USERPROFILE ('.zcode-backup-' + $stamp)
    Write-Step "Backing up existing config to $backupDir"
    New-Item -ItemType Directory -Path $backupDir -Force | Out-Null
    $items = @('AGENTS.md', 'agents', 'commands', 'skills', 'hooks', 'cli\config.json', 'v2\setting.json')
    foreach ($item in $items) {
        $srcPath = Join-Path $TargetDir $item
        if (-not (Test-Path $srcPath)) { continue }
        $destPath = Join-Path $backupDir $item
        $parent = Split-Path -Parent $destPath
        if (-not (Test-Path $parent)) { New-Item -ItemType Directory -Path $parent -Force | Out-Null }
        Copy-Item -Path $srcPath -Destination $destPath -Recurse -Force
    }
    Write-Ok "backup saved"
}

# 4) Copy portable assets (skills are real directories: no symlinks on Windows).
Write-Step "Installing behavior, agents, commands, skills, hooks"
New-Item -ItemType Directory -Path $TargetDir -Force | Out-Null
Copy-Item -Path (Join-Path $SourceDir 'AGENTS.md') -Destination (Join-Path $TargetDir 'AGENTS.md') -Force
foreach ($dir in @('agents', 'commands', 'skills', 'hooks')) {
    $dst = Join-Path $TargetDir $dir
    New-Item -ItemType Directory -Path $dst -Force | Out-Null
    Copy-Item -Path (Join-Path (Join-Path $SourceDir $dir) '*') -Destination $dst -Recurse -Force
    Write-Ok $dir
}

# 5) Merge config templates (existing keys are preserved).
Write-Step "Merging MCP, hooks and settings (existing keys preserved)"
$pyArgs = @()
if ($pyPrefix) { $pyArgs += $pyPrefix }
$pyArgs += @($ApplyScript, '--target', $TargetDir, '--templates', $TemplatesDir, '--python', $pyExe)
if ($pyPrefix) { $pyArgs += @('--python-prefix', $pyPrefix) }
& $pyExe @pyArgs
if ($LASTEXITCODE -ne 0) { throw "apply.py failed with exit code $LASTEXITCODE" }
Write-Ok "config merged"

# 6) Self-test the guard hook.
Write-Step "Verifying the PreToolUse guard"
$hookArgs = @()
if ($pyPrefix) { $hookArgs += $pyPrefix }
$hookArgs += (Join-Path $TargetDir 'hooks\block-dangerous.py')
$null = '{"tool_input":{"command":"rm -rf /"}}' | & $pyExe @hookArgs 2>&1
$hookCode = $LASTEXITCODE
if ($hookCode -eq 2) {
    Write-Ok "guard blocks 'rm -rf /' (exit 2)"
} else {
    Write-Warn2 "guard test returned exit $hookCode (expected 2) - check Python and the hook file"
}

# 7) Done.
Write-Host ""
Write-Host "Done. Next steps (manual):" -ForegroundColor Cyan
Write-Host "  1. Start ZCode and sign in with YOUR OWN account (no credentials were copied)."
Write-Host "  2. Plugins > Marketplace > install the same plugins:"
Write-Host "     browser-use, documents, pdf, presentations, spreadsheets,"
Write-Host "     skill-creator, plugin-creator, visualize, zcode-guide, zcode-site,"
Write-Host "     document-skills, node-repl-host  (image-search is pre-disabled)"
Write-Host "  3. Optional: add your own API keys in Settings > Providers."
Write-Host "  4. Open a new conversation and verify (see README.md 'Verification')."
Write-Host ""
if ($backupDir) {
    Write-Host "Backup of previous config: $backupDir"
} else {
    Write-Host "No previous config found - fresh install."
}
