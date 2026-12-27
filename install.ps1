#Requires -Version 5.1
<#
.SYNOPSIS
    Installs the ZCode "Elite Mode" environment on Windows 11.

.DESCRIPTION
    Copies global behavior (AGENTS.md), subagents, commands, skills and hooks
    into %USERPROFILE%\.zcode, then MERGES the Windows-adapted templates for
    MCP servers, hooks and settings. Existing account/login state and existing
    hooks are preserved.

.PARAMETER TargetDir
    ZCode config directory. Defaults to %USERPROFILE%\.zcode.

.PARAMETER Force
    Continue even if a ZCode process is running.

.PARAMETER WhatIf
    Standard PowerShell switch: show what would happen without changing files.

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File .\install.ps1
#>
[CmdletBinding(SupportsShouldProcess = $true)]
param(
    [string]$TargetDir = (Join-Path $env:USERPROFILE '.zcode'),
    [switch]$Force
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$SourceDir = Join-Path $RepoRoot 'zcode'
$TemplatesDir = Join-Path $RepoRoot 'templates'
$ApplyScript = Join-Path $RepoRoot 'scripts\apply.py'

function Write-Step([string]$Message) { Write-Host "`n==> $Message" -ForegroundColor Cyan }
function Write-Ok([string]$Message)   { Write-Host "    [ok] $Message" -ForegroundColor Green }
function Write-Warn2([string]$Message){ Write-Host "    [warn] $Message" -ForegroundColor Yellow }

if (-not (Test-Path -LiteralPath (Join-Path $SourceDir 'AGENTS.md'))) {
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
$pyAbs = $null
$pyPrefix = ''
$candidates = @(
    @{ Exe = 'python'; Prefix = '' },
    @{ Exe = 'py';     Prefix = '-3' }
)
foreach ($candidate in $candidates) {
    $command = Get-Command $candidate.Exe -ErrorAction SilentlyContinue
    if (-not $command) { continue }
    $probe = @()
    if ($candidate.Prefix) { $probe += $candidate.Prefix }
    $probe += '--version'
    try {
        $output = & $command.Source @probe 2>&1 | Out-String
        if ($LASTEXITCODE -eq 0 -and $output -match 'Python 3') {
            $pyExe = $command.Source
            $pyAbs = $command.Source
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
Write-Ok "Python found: $pyAbs $pyPrefix"

$npxAbs = ''
$npxCommand = Get-Command 'npx.cmd' -ErrorAction SilentlyContinue
if (-not $npxCommand) { $npxCommand = Get-Command 'npx' -ErrorAction SilentlyContinue }
if ($npxCommand) {
    $npxAbs = $npxCommand.Source
    Write-Ok "npx found: $npxAbs"
} else {
    Write-Warn2 "Node.js/npx not found. The MCP servers (context7, memory, playwright) will not start"
    Write-Warn2 "until Node.js LTS is installed:  winget install -e --id OpenJS.NodeJS.LTS"
}

if (-not $PSCmdlet.ShouldProcess($TargetDir, 'Install ZCode Elite Mode')) { return }

# 3) Back up anything that already exists (never touch credentials or projects).
$backupDir = ''
if (Test-Path -LiteralPath $TargetDir) {
    $stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
    $backupDir = Join-Path $env:USERPROFILE ('.zcode-backup-' + $stamp)
    Write-Step "Backing up existing config to $backupDir"
    New-Item -ItemType Directory -Path $backupDir -Force | Out-Null
    $items = @('AGENTS.md', 'agents', 'commands', 'skills', 'hooks', 'cli\config.json', 'v2\setting.json')
    foreach ($item in $items) {
        $srcPath = Join-Path $TargetDir $item
        if (-not (Test-Path -LiteralPath $srcPath)) { continue }
        $destPath = Join-Path $backupDir $item
        $parent = Split-Path -Parent $destPath
        if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent -Force | Out-Null }
        Copy-Item -LiteralPath $srcPath -Destination $destPath -Recurse -Force
    }
    Write-Ok "backup saved"
}

# 4) Copy portable assets (skills are real directories: no symlinks on Windows).
Write-Step "Installing behavior, agents, commands, skills, hooks"
New-Item -ItemType Directory -Path $TargetDir -Force | Out-Null
Copy-Item -LiteralPath (Join-Path $SourceDir 'AGENTS.md') -Destination (Join-Path $TargetDir 'AGENTS.md') -Force
foreach ($dir in @('agents', 'commands', 'skills')) {
    $dst = Join-Path $TargetDir $dir
    New-Item -ItemType Directory -Path $dst -Force | Out-Null
    Get-ChildItem -LiteralPath (Join-Path $SourceDir $dir) -Force |
        Copy-Item -Destination $dst -Recurse -Force
    Write-Ok $dir
}
$hooksDst = Join-Path $TargetDir 'hooks'
New-Item -ItemType Directory -Path $hooksDst -Force | Out-Null
Get-ChildItem -LiteralPath (Join-Path $SourceDir 'hooks') -Filter '*.py' |
    Copy-Item -Destination $hooksDst -Force
Write-Ok 'hooks'

# 5) Merge config templates (existing keys and existing hooks are preserved).
Write-Step "Merging MCP, hooks and settings (existing keys preserved)"
$pyArgs = @()
if ($pyPrefix) { $pyArgs += $pyPrefix }
$pyArgs += @($ApplyScript, '--target', $TargetDir, '--templates', $TemplatesDir,
             '--python', $pyAbs, '--npx', $npxAbs)
& $pyExe @pyArgs
if ($LASTEXITCODE -ne 0) { throw "apply.py failed with exit code $LASTEXITCODE" }
Write-Ok "config merged"

# 6) Self-test the guard hook through .NET Process (robust on PS 5.1: no
#    pipeline encoding quirks, native stderr never becomes a terminating error).
Write-Step "Verifying the PreToolUse guard"
$payload = '{"tool_input":{"command":"rm -rf /"}}'
$hookScript = Join-Path $TargetDir 'hooks\block-dangerous.py'
$psi = New-Object System.Diagnostics.ProcessStartInfo
$psi.FileName = $pyExe
$hookArgList = @()
if ($pyPrefix) { $hookArgList += $pyPrefix }
$hookArgList += $hookScript
$psi.Arguments = ($hookArgList | ForEach-Object { '"' + ($_ -replace '"', '\"') + '"' }) -join ' '
$psi.UseShellExecute = $false
$psi.RedirectStandardInput = $true
$psi.RedirectStandardOutput = $true
$psi.RedirectStandardError = $true
$psi.CreateNoWindow = $true
$proc = [System.Diagnostics.Process]::Start($psi)
$proc.StandardInput.Write($payload)
$proc.StandardInput.Close()
$hookStderr = $proc.StandardError.ReadToEnd()
$hookStdout = $proc.StandardOutput.ReadToEnd()
if (-not $proc.WaitForExit(15000)) {
    try { $proc.Kill() } catch { }
    $hookCode = -1
} else {
    $hookCode = $proc.ExitCode
}
if ($hookCode -eq 2) {
    Write-Ok "guard blocks 'rm -rf /' (exit 2)"
} else {
    Write-Host "Guard self-test failed (exit $hookCode, expected 2)." -ForegroundColor Red
    Write-Host "  args: $($psi.Arguments)" -ForegroundColor DarkGray
    Write-Host "  stdout: [$hookStdout]" -ForegroundColor DarkGray
    Write-Host "  stderr: [$hookStderr]" -ForegroundColor DarkGray
    Write-Host "The hooks are fail-closed; fix Python and re-run before using ZCode." -ForegroundColor Red
    exit 1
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
Write-Host "  4. First MCP run downloads the pinned npm packages; for browser tools run"
Write-Host "     npx playwright install chromium once."
Write-Host "  5. Open a new conversation and verify (see README.md 'Verification')."
Write-Host ""
if ($backupDir) {
    Write-Host "Backup of previous config: $backupDir"
} else {
    Write-Host "No previous config found - fresh install."
}
