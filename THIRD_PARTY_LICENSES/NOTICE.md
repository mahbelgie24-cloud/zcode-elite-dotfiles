# Third-party notices

This repository redistributes skill files copied **unmodified** from the
following upstream projects. Full license texts are stored alongside this file.

| Project | Copyright | License | Skills |
|---|---|---|---|
| [cloudflare/skills](https://github.com/cloudflare/skills) | Cloudflare, Inc. | Apache-2.0 | 22 Cloudflare skills (`agents-sdk`, `basin`, `cf-cli`, `cloudflare*`, `durable-objects`, `frameworks-on-cloudflare`, `gateway-workers`, `k2`, `nextjs-on-cloudflare`, `sandbox-*`, `turnstile-spin`, `web-perf`, `workers-*`, `wrangler`) |
| [anthropics/skills](https://github.com/anthropics/skills) | Anthropic, PBC | Apache-2.0 | `frontend-design`, `webapp-testing` |
| [vercel-labs/skills](https://github.com/vercel-labs/skills) | Vercel, Inc. | MIT | `find-skills` |
| [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | Next Level Builder | MIT | `ui-ux-pro-max` |
| [mattpocock/skills](https://github.com/mattpocock/skills) | Matt Pocock | MIT | `code-review` |
| [obra/superpowers](https://github.com/obra/superpowers) | Jesse Vincent | MIT | `systematic-debugging`, `test-driven-development`, `writing-plans` |
| [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) | Addy Osmani | MIT | `browser-testing-with-devtools`, `security-and-hardening` |

## Modifications

- No skill content was edited, except:
  - `ui-ux-pro-max/SKILL.md`: `${CLAUDE_PLUGIN_ROOT}` paths replaced with
    skill-relative `scripts/search.py` so the skill works outside plugin scope.
  - `code-review/SKILL.md`: removed a reference to `/setup-matt-pocock-skills`,
    which this repository does not ship.
- Directory layout was flattened (symlinks resolved into real directories) for
  Windows compatibility.

Apache-2.0 §4(b) change notices: the two edits above are noted here.

## Trademarks

Cloudflare, Anthropic, Vercel, and other names are trademarks of their
respective owners and are used only for attribution.
