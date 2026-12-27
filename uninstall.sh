#!/usr/bin/env bash
# Restores a ZCode config backup created by install.sh (Linux / macOS).
# Windows users: run uninstall.ps1 instead.
set -euo pipefail

TARGET_DIR="${ZCODE_HOME:-$HOME/.zcode}"
BACKUP_DIR=""
FORCE=0

usage() {
  cat <<'EOF'
Usage: ./uninstall.sh [--backup DIR] [--target DIR] [--force]

  --backup DIR   Backup directory to restore (default: newest ~/.zcode-backup-*)
  --target DIR   ZCode config directory (default: $HOME/.zcode, or $ZCODE_HOME)
  --force        Restore even if a ZCode process appears to be running
  -h, --help     Show this help
EOF
}

while [ $# -gt 0 ]; do
  case "$1" in
    --backup)
      BACKUP_DIR="${2:?--backup needs a directory}"
      shift 2
      ;;
    --target)
      TARGET_DIR="${2:?--target needs a directory}"
      shift 2
      ;;
    --force)
      FORCE=1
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

if [ "$FORCE" -eq 0 ] && command -v pgrep >/dev/null 2>&1 && pgrep -ix '^zcode$' >/dev/null 2>&1; then
  echo "ZCode is running. Close it and re-run, or pass --force." >&2
  exit 1
fi

if [ -z "$BACKUP_DIR" ]; then
  # Timestamped names sort chronologically: the last match is the newest.
  for dir in "$HOME"/.zcode-backup-*; do
    if [ -d "$dir" ]; then
      BACKUP_DIR="$dir"
    fi
  done
fi
if [ -z "$BACKUP_DIR" ] || [ ! -d "$BACKUP_DIR" ]; then
  echo "No .zcode-backup-* directory found under $HOME - nothing to restore." >&2
  echo "This usually means install.sh ran on a fresh config (no previous files)." >&2
  echo "Manual cleanup: remove the hooks block from $TARGET_DIR/cli/config.json and delete" >&2
  echo "  $TARGET_DIR/AGENTS.md, agents/, commands/, skills/, hooks/ that you do not want." >&2
  exit 1
fi

printf 'Restoring from %s into %s\n' "$BACKUP_DIR" "$TARGET_DIR"
mkdir -p "$TARGET_DIR"
cp -a "$BACKUP_DIR/." "$TARGET_DIR/"
printf 'Restored.\n'
printf 'Files that did not exist in the backup (e.g. newly added skills or hooks) were left in place;\n'
printf 'delete them manually if you want a clean ZCode state.\n'
