---
name: verification-gate
description: "Mandatory verification-gate protocol before claiming success, committing, or delivering work. Use after any non-trivial code change, before git commits, and before delivering high-stakes artifacts. Encodes the planner-generator-evaluator loop: hostile code review, executable tests as the gate, critic acceptance. (The claim that this loop adds +5-12pp on SWE-bench-class evals is unverified — no primary source cited.)"
---

# Verification Gate Protocol

بوابة التحقق حلقة جودة معتمدة في هذا الإعداد (ادعاء أثر رقمي محدد غير مؤكد لغياب مصدر أولي). طبّقها كلما:

- أنجزت تغييراً جوهرياً (multi-file، منطق جديد، تغيير سلوك).
- اقتربت من commit أو تسليم.
- طلب المستخدم شيئاً "عالي الأهمية".

## التسلسل الإلزامي

1. **مراجعة عدائية أولاً** — أطلق `elite-code-reviewer` على الـ diff (وليس مراجعة ذاتية). أصلح كل [P0]/[P1].
2. **بوابة تنفيذية لا نقدية** — الأداة الفاصلة هي اختبارات/build/lint قابلة للتنفيذ فعلياً، لا نقد نصي. شغّل وأبلغ النتيجة حرفياً (pass/fail + أرقام). ملاحظة بحثية: جودة الاختبارات تحدد قيمة البوابة — اختبارات ضعيفة تجعل التغذية الراجعة ضوضاء (ExecCritic 2026).
3. **فحص الانحدار المجاور** — افحص الكود المحيط والموثقات والاختبارات المرتبطة بالسلوك المتغير.
4. **بوابة القبول النهائية** (للمخرجات الحرجة فقط) — `elite-critic` مع الطلب الأصلي → ACCEPT/REVISE. REVISE = عالج وأعد البوابة.
5. **التقرير الصادق** — النتائج كما هي. فشل = يُقال كفشل مع المخرجات. خطوة متجاوَزة = تُذكر صراحة.

## الممنوعات

- ادعاء نجاح بلا تنفيذ فعلي.
- استبدال الاختبارات التنفيذية بمراجعة نصية.
- تخطي المراجعة "لأن التغيير بسيط" — البساطة تُقدَّر من حجم diff لا من الشعور.
