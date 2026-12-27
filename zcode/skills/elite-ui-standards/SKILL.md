---
name: elite-ui-standards
description: Mandatory UI standards for any interface work — design tokens first (OKLCH colors, spacing, radii, motion tokens), RTL/Arabic typography, WCAG 2.2 AA, dark mode, reduced motion, View Transitions, the elite-ui-reviewer visual gate, and free-UI-tools-only policy. Use before writing or reviewing any UI component, screen, style, token file, or UI library choice.
---

# Elite UI Standards

**Trigger conditions:** any UI/frontend task — new screen or component, styling/CSS, design tokens, layout, RTL/Arabic text, accessibility, dark mode, motion/animation, visual review, or choosing UI libraries.

**Objective:** enforce elite-level, token-driven, accessible UI with zero exceptions and zero paid UI services.

## Non-negotiables

- أي عمل UI: مستوى النخبة إلزاماً — tokens أولاً (ألوان OKLCH + مقياس مسافات + أنصاف أقطار + motion tokens)، ولا ألوان/مسافات سحرية خارج الـtokens.
- RTL: إن كان المشروع عربي أو RTL فاستخدم خصائص CSS logical حصراً، line-height ~1.7 للنص العربي، صفر letter-spacing على النص العربي، و`tabular-nums` لعرض المال دائماً.
- WCAG 2.2 AA باب إلزامي: `:focus-visible` قوي، targets ≥24px (44px أفضل)، focus غير محجوب (scroll-padding)، مسوح axe صفر مخالفات.
- Dark mode عبر tokens دلالية (`light-dark()`/`@theme`)؛ motion مقيد بـ`prefers-reduced-motion`؛ View Transitions للتنقل حيث يدعم.
- بوابة UI إلزامية: `elite-ui-reviewer` على لقطات Playwright حقيقية لكل شاشة (فاتح/داكن، RTL/LTR) قبل التسليم — لا حكم بصري ذاتي.
- أدوات UI مجانية فقط ($0): Tailwind v4 / Base UI / Lucide / Playwright MCP — لا خدمة مدفوعة.

## Procedure

1. Read the project's design tokens / design-language doc first; judge every screen against it, not against taste.
2. Before delivery, dispatch `elite-ui-reviewer` on real Playwright screenshots (light/dark, RTL/LTR) — never self-approve visuals.
3. For design lookups use `~/.zcode/skills/ui-ux-pro-max/SKILL.md`; for visual/UX craft guidance use `~/.zcode/skills/frontend-design/SKILL.md`.
4. Cost decisions for UI tooling follow `~/.zcode/skills/elite-zero-cost/SKILL.md`.
