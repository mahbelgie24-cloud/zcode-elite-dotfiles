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

## Release integrity

- **Signed commits and tags**: maintainers sign commits and tags with an
  Ed25519 SSH key (`SHA256:GqDLXQo3dCFcls1TsHiOmJ4zVYhD3b5AI0Xc4gn31+U`).
  The public key is published in [`.github/allowed_signers`](.github/allowed_signers).
  Verify locally:
  ```bash
  git -c gpg.ssh.allowedSignersFile=.github/allowed_signers log --show-signature -1
  git -c gpg.ssh.allowedSignersFile=.github/allowed_signers tag -v v1.1.0
  ```
- **Attested release artifacts**: archives (`.tar.gz`, `.zip`) are built in
  GitHub Actions from the signed tag and attested with SLSA build provenance
  via `actions/attest-build-provenance`. Verify a downloaded archive:
  ```bash
  gh attestation verify zcode-elite-dotfiles-v1.1.0.tar.gz \
    -R mahbelgie24-cloud/zcode-elite-dotfiles
  sha256sum -c SHA256SUMS
  ```
- **Immutable releases** (recommended setting): enable *Settings → General →
  Releases → Enable release immutability*; once enabled, published releases
  cannot be modified or have assets replaced after publication.

## Scope

- **Hooks** (`zcode/hooks/*.py`) are a defense-in-depth guard, not a sandbox.
  They block common catastrophic shell commands and format edited files only
  when a project opts in. Do not rely on them as your only protection.
- **MCP servers** are launched through `npx` from the public npm registry.
  They run with your user privileges and network access.
- **Skills** are copied from third-party open-source repositories; see
  [ATTRIBUTION.md](ATTRIBUTION.md). Review a skill before enabling it on
  untrusted projects.
