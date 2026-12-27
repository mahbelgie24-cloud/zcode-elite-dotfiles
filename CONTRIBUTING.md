# Contributing

Thanks for helping improve ZCode Elite Mode. This repo is intentionally small:
plain files, no build step, no dependencies beyond Python 3 (and Node.js for
MCP servers).

## Guidelines

1. **Never commit secrets or personal data.** No API keys, tokens, emails,
   machine paths (`/home/<user>`), project names, `MEMORY.md`, sessions, logs,
   or workspace data. Use the placeholders in `templates/` instead.
2. **Keep it portable.** `zcode/AGENTS.md`, `agents/`, `commands/`, `hooks/`
   and `templates/` must work on Windows, Linux and macOS. Platform-specific
   paths are resolved at install time by `scripts/apply.py`.
3. **Windows templates live in `templates/`**, not hard-coded in the installer.
4. **Third-party skills** must keep their upstream license and be listed in
   `ATTRIBUTION.md`.
5. **Test before opening a PR:**
   ```bash
   python3 -m unittest discover -s tests -v
   python3 -m py_compile scripts/apply.py zcode/hooks/*.py tests/*.py
   python3 -c "import json,glob; [json.load(open(f)) for f in glob.glob('templates/*.json')]"
   bash -n install.sh uninstall.sh && shellcheck install.sh uninstall.sh
   ```
   The same checks run in CI (`.github/workflows/validate.yml`).

## Commit style

Short imperative subject (`add: ...`, `fix: ...`, `docs: ...`), one logical
change per commit.
