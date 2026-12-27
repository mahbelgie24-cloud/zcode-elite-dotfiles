---
name: elite-zero-cost
description: Zero-cost financial policy — no paid services, plan upgrades, payment cards, or free-quota overruns in any project; verify every new tool/service is truly free (including future billing), set CI spending limit to $0 before fixing bills, prefer free alternatives (Trivy + Dependabot + gitleaks instead of paid GHAS), and keep off-device backups on USB. Use before adopting any tool, service, CI feature, or token-increasing feature.
---

# Elite Zero-Cost Policy

**Trigger conditions:** any decision involving a new tool, service, subscription, plan, CI feature, storage/backup path, or any feature that increases token consumption.

**Objective:** guarantee the project costs exactly $0 — not one cent — in every project, for any reason.

## Non-negotiables

- **صفر تكلفة مالية مطلقاً — لا سنت واحد، في أي مشروع، لأي سبب**: لا خدمات مدفوعة، لا ترقية خطط، لا بطاقة دفع لأي خدمة، لا تجاوز حصص مجانية. الاستثناء الوحيد: حزم MCP المثبّتة (context7/memory/playwright) تُنزَّل مجاناً عبر npm عند أول تشغيل.
- قبل أي أداة/خدمة جديدة: تحقق أنها مجانية فعلاً (بما فيها الفواتير المستقبلية: الدقائق، التخزين، المقاعد) — والبديل المجاني أولًا.
- CI مستقبلاً: ضبط `Actions spending limit = $0` **قبل** أي إصلاح فواتير — يوقف عند الحصة المجانية ولا يجاوزها أبداً. CodeQL على repo خاص = GHAS مدفوع → تبقى workflow_dispatch معطلة؛ البديل المجاني: Trivy + Dependabot + gitleaks.
- R2 يتطلب بطاقة حتى في الفئة المجانية → مسار الـoff-device = USB فقط.

## Procedure

1. Before adopting a tool/service, verify current and future billing (minutes, storage, seats, overage); if any paid path exists, choose the free alternative or refuse.
2. Any token-increasing feature requires explicit user approval — see `~/.zcode/skills/elite-runtime-policy/SKILL.md`.
3. For public repos, prefer the free GitHub features (public CI, CodeQL, secret scanning, rulesets) over paid GHAS.
