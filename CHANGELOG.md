# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and this project adheres to [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [1.0.0] - 2026-12-27

### Added

- Global behavior `AGENTS.md` (Elite Mode), 7 subagents, 4 commands.
- 34 skills (copied from open-source repositories, see `ATTRIBUTION.md`).
- Hooks: `block-dangerous.py` (PreToolUse guard) and `format-on-edit.py`
  (PostToolUse formatter).
- Windows 11 installer `install.ps1` and Linux/macOS installer `install.sh`,
  plus `uninstall.*` restore scripts.
- Cross-platform `scripts/apply.py` with hook-aware merge, fill-missing
  settings merge, and platform-specific MCP commands.
- Templates for MCP servers (pinned npm packages), hooks, plugins and settings.
- CI: JSON/Python/Shell/PowerShell checks, unit tests, Linux + Windows E2E
  install, gitleaks secret scan, OpenSSF Scorecard, Dependabot.
- MIT `LICENSE`, `THIRD_PARTY_LICENSES/`, `SECURITY.md`, `CONTRIBUTING.md`,
  `CODE_OF_CONDUCT.md`, `SUPPORT.md`, issue forms and PR template.
