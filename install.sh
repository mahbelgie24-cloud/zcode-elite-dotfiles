#!/usr/bin/env bash
# Installs the ZCode "Elite Mode" environment on Linux / macOS.
# Windows users: run install.ps1 instead.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SOURCE_DIR="$REPO_ROOT/zcode"
TEMPLATES_DIR="$REPO_ROOT/templates"
APPLY_SCRIPT="$REPO_ROOT/scripts/apply.py"

TARGET_DIR="${ZCODE_HOME:-$HOME/.zcode}"
FORCE=0
DRY_RUN=0

usage() {
  cat <<'EOF'
Usage: ./install.sh [--target DIR] [--force] [--dry-run]

  --target DIR   ZCode config directory (default: $HOME/.zcode, or $ZCODE_HOME)
  --force        Install even if a ZCode process appears to be running
  --dry-run      Show what would be installed and exit without changing anything
  -h, --help     Show this help
EOF
}

while [ $# -gt 0 ]; do
  case "$1" in
    --target)
      TARGET_DIR="${2:?--target needs a directory}"
      shift 2
      ;;
    --force)
      FORCE=1
      shift
      ;;
    --dry-run)
      DRY_RUN=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      usage
      exit 2
      ;;
  esac
done

say()  { printf '\n==> %s\n' "$1"; }
ok()   { printf '    [ok] %s\n' "$1"; }
warn() { printf '    [warn] %s\n' "$1"; }

if [ ! -f "$SOURCE_DIR/AGENTS.md" ]; then
  echo "Run this script from inside the zcode-elite-dotfiles repository." >&2
  exit 1
fi

zcode_running() {
  command -v pgrep >/dev/null 2>&1 && pgrep -ix '^zcode$' >/dev/null 2>&1
}
if [ "$FORCE" -eq 0 ] && zcode_running; then
  echo "ZCode is running. Close it and re-run, or pass --force." >&2
  exit 1
fi

PYTHON="${PYTHON:-python3}"
if ! command -v "$PYTHON" >/dev/null 2>&1 ||
   ! "$PYTHON" -c 'import sys; sys.exit(0 if sys.version_info[0] == 3 else 1)' 2>/dev/null; then
  echo "Python 3 was not found (set PYTHON=/path/to/python3 or install python3)." >&2
  echo "The hooks are fail-closed: without Python, ZCode's Bash tool would be blocked." >&2
  exit 1
fi
# GUI-launched ZCode may not inherit the shell PATH: use absolute paths.
PYTHON_ABS="$(command -v "$PYTHON")"
ok "Python found: $PYTHON_ABS ($("$PYTHON_ABS" --version 2>&1))"

NPX_ABS="$(command -v npx 2>/dev/null || true)"
if [ -z "$NPX_ABS" ]; then
  warn "npx not found. The MCP servers (context7, memory, playwright) will not start"
  warn "until Node.js is installed (https://nodejs.org or your package manager)."
else
  ok "npx found: $NPX_ABS"
fi

if [ "$DRY_RUN" -eq 1 ]; then
  say "Dry run - nothing was changed"
  echo "    target:   $TARGET_DIR"
  echo "    python:   $PYTHON_ABS"
  echo "    npx:      ${NPX_ABS:-<missing>}"
  echo "    would copy: AGENTS.md, agents/, commands/, skills/, hooks/*.py"
  echo "    would merge: cli/config.json, v2/setting.json (existing keys preserved)"
  if [ -d "$TARGET_DIR" ]; then
    echo "    would back up existing config to: $HOME/.zcode-backup-<timestamp>"
  fi
  exit 0
fi

BACKUP_DIR=""
if [ -d "$TARGET_DIR" ]; then
  BACKUP_DIR="$HOME/.zcode-backup-$(date +%Y%m%d-%H%M%S)"
  say "Backing up existing config to $BACKUP_DIR"
  mkdir -p "$BACKUP_DIR"
  for item in AGENTS.md agents commands skills hooks cli/config.json v2/setting.json; do
    src="$TARGET_DIR/$item"
    [ -e "$src" ] || continue
    mkdir -p "$BACKUP_DIR/$(dirname "$item")"
    cp -a "$src" "$BACKUP_DIR/$item"
  done
  ok "backup saved"
fi

say "Installing behavior, agents, commands, skills, hooks"
mkdir -p "$TARGET_DIR"
cp -f "$SOURCE_DIR/AGENTS.md" "$TARGET_DIR/AGENTS.md"
for dir in agents commands skills; do
  mkdir -p "$TARGET_DIR/$dir"
  # Repo ships real directories; replace stale symlinks from older installs.
  find "$TARGET_DIR/$dir" -mindepth 1 -maxdepth 1 -type l -delete
  cp -a "$SOURCE_DIR/$dir/." "$TARGET_DIR/$dir/"
  ok "$dir"
done
mkdir -p "$TARGET_DIR/hooks"
cp -f "$SOURCE_DIR/hooks/"*.py "$TARGET_DIR/hooks/"
ok "hooks"

say "Merging MCP, hooks and settings (existing keys preserved)"
"$PYTHON_ABS" -I "$APPLY_SCRIPT" --target "$TARGET_DIR" --templates "$TEMPLATES_DIR" \
  --python "$PYTHON_ABS" --npx "$NPX_ABS"
ok "config merged"

say "Verifying the PreToolUse guard"
hook_code=0
printf '%s' '{"tool_input":{"command":"rm -rf /"}}' |
  "$PYTHON_ABS" -I "$TARGET_DIR/hooks/block-dangerous.py" || hook_code=$?
if [ "$hook_code" -eq 2 ]; then
  ok "guard blocks 'rm -rf /' (exit 2)"
else
  echo "Guard self-test failed (exit $hook_code, expected 2)." >&2
  echo "The hooks are fail-closed; fix Python and re-run before using ZCode." >&2
  exit 1
fi

cat <<'EOF'

Done. Next steps (manual):
  1. Start ZCode and sign in with YOUR OWN account (no credentials were copied).
  2. Plugins > Marketplace > install:
     browser-use, documents, pdf, presentations, spreadsheets,
     skill-creator, plugin-creator, visualize, zcode-guide, zcode-site,
     document-skills, node-repl-host  (image-search is pre-disabled)
  3. Optional: add your own API keys in Settings > Providers.
  4. First MCP run downloads the pinned npm packages; for browser tools run
     `npx playwright install chromium` once.
  5. Open a new conversation and verify (see README.md "Verification").
EOF
if [ -n "$BACKUP_DIR" ]; then
  printf '\nBackup of previous config: %s\n' "$BACKUP_DIR"
else
  printf '\nNo previous config found - fresh install.\n'
fi
