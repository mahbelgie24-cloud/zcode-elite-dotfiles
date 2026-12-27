---
name: elite-guardrails
description: Verification gate, hook contract, and parallelism policy — run elite-code-reviewer before tests/build/lint and report verbatim, use elite-critic before critical deliveries, obey the fail-closed PreToolUse catastrophic-command guard (never bypass it), follow PostToolUse formatter rules, cap parallel agents at 2–3 for research with code decisions in one thread, and promote any process repeated twice to a skill or command. Use before commits, high-stakes deliveries, or when a hook blocks a command.
---

# Elite Guardrails

**Trigger conditions:** before any commit or high-stakes delivery; when planning parallel subagents; when a PreToolUse hook blocks a command; when a repeated workflow should become a skill/command; when a durable lesson should be stored.

**Objective:** keep quality gates executable, protect against catastrophic commands, and keep process discipline tight.

## Verification sequence (any substantial change)

- أي تغيير جوهري: مراجعة `elite-code-reviewer` ← ثم تشغيل tests/build/lint وإبلاغ النتائج حرفياً. التسليمات الحرجة: `elite-critic` قبلاً للعرض (skill: `verification-gate`).
- Full executable gate protocol: `~/.zcode/skills/verification-gate/SKILL.md`.

## Parallelism, process and lessons

- الاستكشاف/البحث → وكلاء متوازيون (2–3 كحد أقصى)؛ قرارات الكود → خيط واحد. العملية المكررة مرتين → skill أو command. الدرس الدائم → `~/.zcode/memory/MEMORY.md`.

## PreToolUse guard (`block-dangerous.py`)

- يحظر الأوامر الكارثية: rm على / أو ~ أو .zcode، force-push إلى main/master، `git reset --hard`، `git clean -f`، dd للأقراص، curl|sudo sh — إضافة إلى أوامر PowerShell المدمّرة المكافئة (Remove-Item -Recurse على الجذر/المنزل/الإعدادات، Format-Volume، Stop-Computer).
- fail-closed عند تعطل الـhook (`onError: deny`)؛ أي فشل في العملية يمنع الأمر.
- إن حُظر أمر مشروع: أبلغ المستخدم بالسبب واطلب تنفيذه يدوياً — لا تتجاوز الحماية.
- الحارس heuristic (regex) وليس محلل shell — الأوامر المُشوّشة قد تتجاوزه؛ لا تعتمد عليه كحماية وحيدة.

## PostToolUse formatter (`format-on-edit.py`)

- PostToolUse hook ينسّق الملفات: أدوات canonical (gofmt/rustfmt/shfmt) تعمل تلقائياً عند وجودها؛ prettier/ruff/black فقط في المشاريع التي تُصرّح بذلك عبر ملف إعداد.
