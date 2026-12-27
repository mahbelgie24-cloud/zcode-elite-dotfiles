# Security Policy

## Secrets

This repository must never contain credentials. It intentionally excludes:

- `credentials.json`, `credential-source`, `v2/config.json`, `v2/provider_config.json`
- `certs/*.key`, `certs/*.pem`, `.env*`, `auth.json`
- `memory/MEMORY.md`, `memory.json`, sessions, logs, workspace data

CI runs [gitleaks](https://github.com/gitleaks/gitleaks) on every push, and
`.gitignore` blocks these paths. If you add a template, use placeholders
(`{{TARGET}}`, `{{PYTHON}}`) — never real values.

## Reporting a vulnerability

Open a private [security advisory](https://github.com/mahbelgie24-cloud/zcode-elite-dotfiles/security/advisories/new)
(or email the maintainer listed on the GitHub profile). Please do not open a
public issue for security problems. Include the affected file, impact, and a
minimal reproduction.

## Scope

- **Hooks** (`zcode/hooks/*.py`) are a defense-in-depth guard, not a sandbox.
  They block common catastrophic shell commands and format edited files only
  when a project opts in. Do not rely on them as your only protection.
- **MCP servers** are launched through `npx` from the public npm registry.
  They run with your user privileges and network access.
- **Skills** are copied from third-party open-source repositories; see
  [ATTRIBUTION.md](ATTRIBUTION.md). Review a skill before enabling it on
  untrusted projects.
