# ZCode — Elite Mode (dotfiles for Windows 11)

حزمة إعدادات جاهزة تنقل بيئة تطوير ZCode "Elite Mode" إلى جهاز Windows 11 جديد:
السلوك العام التلقائي في كل المحادثات، الوكلاء الفرعيون، الأوامر، المهارات،
الـhooks، خوادم MCP، وإعدادات التطبيق — **بدون** أي مفاتيح API أو حسابات أو
مشاريع أو جلسات أو ذاكرة شخصية.

## المتطلبات (كلها مجانية)

| الأداة | لماذا | التثبيت |
|---|---|---|
| ZCode لنظام Windows | التطبيق نفسه | من الموقع الرسمي |
| Python 3 | الـhooks (fail-closed) + دمج الإعدادات | `winget install -e --id Python.Python.3.12` |
| Node.js LTS | خوادم MCP عبر `npx` | `winget install -e --id OpenJS.NodeJS.LTS` |
| Git (اختياري) | استنساخ المستودع | `winget install -e --id Git.Git` |

## التثبيت

1. أغلق ZCode تماماً (بما في ذلك أيقونة النظام).
2. انسخ المجلد إلى الجهاز (استنساخ من مستودع خاص أو فكّ zip من USB).
   إذا حمّلت zip من الإنترنت وفشل التشغيل بسبب الحظر، شغّل مرة واحدة:
   ```powershell
   Get-ChildItem -Recurse | Unblock-File
   ```
3. افتح PowerShell داخل مجلد المستودع وشغّل:
   ```powershell
   powershell -ExecutionPolicy Bypass -File .\install.ps1
   ```
4. السكربت:
   - يتحقق من Python (و Node.js) ويطبع أوامر `winget` إن غابا،
   - يأخذ نسخة احتياطية لأي إعدادات موجودة في `%USERPROFILE%\.zcode-backup-<timestamp>`،
   - ينسخ `AGENTS.md`, `agents/`, `commands/`, `skills/` (35 مهارة كمجلدات حقيقية)، `hooks/`،
   - **يدمج** (لا يستبدل) `cli\config.json` و`v2\setting.json` مع الحفاظ على حسابك وتسجيلات دخولك،
   - يختبر hook الحماية تلقائياً.

### خطوات يدوية بعد التثبيت

1. افتح ZCode وسجّل الدخول **بحسابك أنت**.
2. `Plugins` → Marketplace → ثبّت الإضافات نفسها:
   `browser-use`, `documents`, `pdf`, `presentations`, `spreadsheets`,
   `skill-creator`, `plugin-creator`, `visualize`, `zcode-guide`, `zcode-site`,
   `document-skills`, `node-repl-host`.
   (`image-search` مُعطّلة مسبقاً في الإعدادات.)
3. اختياري: أضف مفاتيح API الخاصة بك من `Settings` → `Providers`.

## التحقق

1. **hook الحماية** — من PowerShell:
   ```powershell
   '{"tool_input":{"command":"rm -rf /"}}' | python "$env:USERPROFILE\.zcode\hooks\block-dangerous.py"
   echo $LASTEXITCODE   # يجب أن يطبع 2
   ```
2. **السلوك العام**: افتح محادثة جديدة — يجب أن يلتزم الوكيل بسلوك Elite Mode
   (العربية، خطة قبل التنفيذ، مراجعة، تحقق، صفر تكلفة).
3. **الأوامر**: `/elite`, `/research`, `/review-full`, `/verify`.
4. **الوكلاء**: `elite-architect`, `elite-code-reviewer`, `elite-critic`,
   `elite-debugger`, `elite-researcher`, `elite-security-auditor`, `elite-ui-reviewer`.
5. **المهارات**: 35 مهارة ظاهرة في قائمة المهارات.
6. **MCP**: أدوات `context7`, `memory`, `playwright` تعمل (تحتاج Node.js واتصال إنترنت
   أول مرة لتنزيل الحزم عبر `npx`).
7. **الإعدادات**: `toolSearchMode = auto`، `memoryEnabled = false`،
   عرض التفكير والمهام، والوكلاء في الخلفية.
8. تأكد أن `%USERPROFILE%\.zcode\cli\config.json` لا يحتوي أي مسار من جهاز المصدر.

## البنية

```
zcode-elite-dotfiles/
├── install.ps1                 # مثبّت Windows 11
├── uninstall.ps1               # استرجاع أحدث نسخة احتياطية
├── templates/
│   ├── cli.config.template.json   # MCP + hooks + plugins (مسارات Windows)
│   └── setting.template.json      # مفاتيح تفضيلات عامة فقط
├── scripts/apply.py            # دمج القوالب في الإعدادات الموجودة
└── zcode/
    ├── AGENTS.md               # السلوك العام (Elite Mode)
    ├── agents/                 # 7 وكلاء فرعيين
    ├── commands/               # 4 أوامر
    ├── hooks/                  # block-dangerous.py + format-on-edit.py
    └── skills/                 # 35 مهارة (مجلدات حقيقية)
```

## ما لا يُنقل (مقصود)

- **الأسرار**: `credentials.json`, `provider_config.json`, `v2/config.json` (مفاتيح API)،
  `certs/*.key`، أي `apiKey`.
- **بيانات المستخدم**: `memory/MEMORY.md`, `memory.json`, `workspace/`، الجلسات
  (`cli/agents/`, `cli/db/`)، السجلات، الكاش، النسخ الاحتياطية.
- **الإضافات**: لا تُنسخ ملفاتها (364MB كاش) — تُثبّت من Marketplace.
- **المشاريع**: أي مسار خاص بجهاز المصدر.

## الترخيص والمراجع

- الإعدادات والسكربتات والأوامر والوكلاء: عمل أصلي، مفتوح للاستخدام الحر.
- المهارات (35) منسوخة من مستودعات مفتوحة المصدر — القائمة والتراخيص في [ATTRIBUTION.md](ATTRIBUTION.md).

## ملاحظات Windows

- **Symlinks**: مهارات المصدر كانت 25 منها روابط رمزية إلى `~/.agents/skills`؛
  هنا نُسخت كمجلدات حقيقية لتعمل على Windows دون صلاحيات خاصة.
- **Hooks**: `block-dangerous.py` يفترض أوامر bash (`rm`, `git push --force`,
  `git reset --hard`...). إن كان ZCode على Windows يستخدم PowerShell فقط، فأوامر مثل
  `Remove-Item -Recurse` غير مغطاة حالياً. `onError: deny` يعني أن غياب Python
  يعطّل أداة Bash — لذلك المثبّت يتحقق من Python قبل تفعيل الـhooks.
- **MCP**: يُشغَّل عبر `cmd /c npx -y <package>` بدل مسارات Node المطلقة.
- **الإضافات الخاصة بالنظام** (computer-use, android-emulator, ios-simulator, zcode-cua)
  لم تكن مفعّلة على جهاز المصدر ولا تُثبّت هنا.

## التحديث / إعادة التثبيت

شغّل `install.ps1` مرة أخرى — آمن ومتكرر (idempotent)، ويأخذ نسخة احتياطية جديدة
قبل الدمج.

## التراجع

```powershell
powershell -ExecutionPolicy Bypass -File .\uninstall.ps1
# أو لنسخة محددة:
powershell -ExecutionPolicy Bypass -File .\uninstall.ps1 -BackupDir "$env:USERPROFILE\.zcode-backup-20261227-120000"
```
