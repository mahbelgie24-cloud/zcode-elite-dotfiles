---
name: elite-runtime-policy
description: Runtime, model, context, and memory policy — ListModels is the source of truth for available models and stale provider ids must never be pinned; subagents inherit the session model unless explicitly pinned; context compaction and toolSearchMode=auto with a user alert at ~60% of the window; Workspace Memory stays disabled and ~/.zcode/memory/MEMORY.md is the single canonical durable store; token-billed APIs need explicit approval for token-increasing features; durable user preferences are recorded and pruned. Use when choosing models/providers, configuring context/tools/memory, or adding any token-increasing feature.
---

# Elite Runtime Policy

**Trigger conditions:** model/provider selection; pinning a subagent model; context-window or compaction behavior; tool search settings; workspace memory; token cost approval; recording durable user preferences.

**Objective:** keep model usage truthful to runtime capabilities, context lean, and memory in one canonical store.

## Models

- النموذج النشط يُحدَّد من إعدادات المستخدم. مصدر الحقيقة للنماذج المتاحة هو `ListModels` — ممنوع تثبيت معرّف provider لم يعد موجوداً في ملفات الوكلاء.
- الوكلاء الفرعيون يرثون نموذج الجلسة (Inherit) افتراضياً؛ ثبّت نموذجاً محدداً فقط عند ضرورة صريحة.

## Context and tokens

- ضغط السياق تلقائي؛ `toolSearchMode = auto` لتقليل تعريفات الأدوات. أبلغ المستخدم عند تجاوز ~60% من نافذة السياق بدل الانتظار حتى الضغط.
- Workspace Memory معطّلة قصداً: استخراجها يستهلك توكنات ويرسل سياق المحادثة للنموذج. الذاكرة الدائمة = `~/.zcode/memory/MEMORY.md` (المخزن الوحيد المعتمد).
- أي مزود API محاسَب بالتوكن (peak/off-peak)؛ أي ميزة تزيد التوكنات تتطلب موافقة صريحة تحت حكم zero-cost.

## Memory

- When the user states a durable preference (style, stack, conventions), record it in `~/.zcode/memory/MEMORY.md` (or AGENTS.md for global rules) so every future session inherits it.
- Keep MEMORY.md and AGENTS.md high-signal: prune obsolete lines instead of accumulating.
