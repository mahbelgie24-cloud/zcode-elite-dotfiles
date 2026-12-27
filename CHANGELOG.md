# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and this project adheres to [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [1.1.0] - 2026-12-27

### Changed

- Refactored `zcode/AGENTS.md` into a ~1.1k-token core constitution using
  Progressive Disclosure (58 -> 49 lines, ~2,376 -> ~1,091 cl100k tokens);
  domain procedures moved to skills.
- Added anti-loop circuit breakers to the execution protocol.
- `install.sh` now replaces stale symlinks in `~/.zcode/skills` with real
  directories, so syncing an existing install works.

### Added

- `elite-ui-standards`, `elite-zero-cost`, `elite-guardrails`,
  `elite-runtime-policy` skills (migrated verbatim from `AGENTS.md`).
- `deep-research` now embeds the core research invariants from `AGENTS.md`.
- `release.yml` workflow: tests, clean archives (`.tar.gz` / `.zip`),
  `SHA256SUMS`, SLSA build provenance via `actions/attest-build-provenance`,
  and GitHub Release creation on `v*` tags.
- `.github/allowed_signers` publishing the SSH signing key for local
  verification of signed commits and tags.

### Security

- Commits and tags are SSH-signed (Ed25519).
- Release artifacts carry SLSA build provenance attestations.
- Repository ruleset requires signed commits on `main`.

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
