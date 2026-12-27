---
name: deep-research
description: Deep multi-source research protocol with parallel elite-researcher fan-out, primary-source citations with dates, and explicit confidence levels. Use for fast-moving factual or technical questions, "latest/best practice" requests, benchmark or version lookups, and any research that will drive a decision. Enforces the research standards in the user's AGENTS.md.
---

# Deep Research Protocol

## متى

- أي سؤال سريع التغير (أحدث التقنيات، أفضل الممارسات، benchmarks، إصدارات).
- أي ادعاء سيُبنى عليه قرار.
- طلب صيغ بـ "الأحدث" أو "وفق أعلى المعايير".

## قواعد من AGENTS.md (إلزامية — حرفياً)

- For any fast-moving factual/technical claim ("الأحدث", best practice, benchmarks, versions): search the web, prefer primary sources (official docs, papers) with dates, and cite links.
- State the source date when the topic moves fast. Never present stale knowledge as current.

## البروتوكول

1. **التقسيم**: 2-4 محاور مستقلة قابلة للتفرع المتوازي.
2. **التفرع**: أطلق `elite-researcher` لكل محور في رسالة واحدة (حد 3 متوازية لتجنب تجاوز حد التوازي). اشترط: مصادر أولية (وثائق رسمية، أوراق، leaderboards)، تاريخ لكل مصدر، خلاصة ≤2000 توكن لكل وكيل.
3. **التحقق المتقاطع**: الادعاءات المفصلية تُؤكد من مصدرين مستقلين أو مصدر أولي واحد صريح.
4. **التركيب**: نتائج مرتبة بالأهمية + جدول مصادر (اسم، تاريخ، رابط) + درجة ثقة لكل ادعاء.
5. **قواعد صارمة**: بلا تاريخ = غير مؤكد؛ أرقام vendor benchmarks عن منافسين = تسويق حتى تُثبت؛ المعرفة القديمة لا تُقدم كحديثة؛ تاريخ اليوم يُذكر في بداية أي تقرير بحثي.
6. **التسليم**: البحث الطويل → ملف في مساحة العمل + ملخص مركز في المحادثة (انضباط السياق).

## علامات المعايير المرجعية الحالية (تُحدث بكل بحث)

- SWE-bench Verified: متشبع/متقاعد منذ سبتمبر 2026 — استخدم Terminal-Bench، SWE-Lancer، LiveCodeBench.
- ادعاءات multi-agent تحقق دائماً: هل المهمة قراءة/بحث متوازي (ينفع) أم كتابة كود بقرارات (خيط واحد).
