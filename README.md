# ZCode — Elite Mode (dotfiles)

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS-blue.svg)](#التثبيت)
[![validate](https://github.com/mahbelgie24-cloud/zcode-elite-dotfiles/actions/workflows/validate.yml/badge.svg)](https://github.com/mahbelgie24-cloud/zcode-elite-dotfiles/actions/workflows/validate.yml)

حزمة إعدادات جاهزة تنقل بيئة تطوير ZCode "Elite Mode" إلى جهاز جديد:
السلوك العام التلقائي في كل المحادثات، الوكلاء الفرعيون، الأوامر، المهارات،
الـhooks، خوادم MCP، وإعدادات التطبيق — **بدون** أي مفاتيح API أو حسابات أو
مشاريع أو جلسات أو ذاكرة شخصية.

يدعم **Windows 11** (`install.ps1`) و **Linux / macOS** (`install.sh`).

## المتطلبات (كلها مجانية)

| الأداة | لماذا | التثبيت |
|---|---|---|
| ZCode لنظام Windows | التطبيق نفسه | من الموقع الرسمي |
| Python 3 | الـhooks (fail-closed) + دمج الإعدادات | `winget install -e --id Python.Python.3.12` |
| Node.js LTS | خوادم MCP عبر `npx` | `winget install -e --id OpenJS.NodeJS.LTS` |
| Git (اختياري) | استنساخ المستودع | `winget install -e --id Git.Git` |

## التثبيت

### Windows 11

1. أغلق ZCode تماماً (بما في ذلك أيقونة النظام).
2. انسخ المجلد إلى الجهاز (استنساخ من المستودع أو فكّ zip).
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
   - ينسخ `AGENTS.md`, `agents/`, `commands/`, `skills/` (38 مهارة كمجلدات حقيقية)، `hooks/`،
   - **يدمج** (لا يستبدل) `cli\config.json` و`v2\setting.json` مع الحفاظ على حسابك وتسجيلات دخولك،
   - يختبر hook الحماية تلقائياً.

### Linux / macOS

```bash
git clone https://github.com/mahbelgie24-cloud/zcode-elite-dotfiles.git
cd zcode-elite-dotfiles
./install.sh            # أو: bash install.sh
```

- المسار الافتراضي: `~/.zcode` (يمكن تغييره بـ `--target DIR` أو `ZCODE_HOME=...`).
- إن كان ZCode يعمل: أغلقه أو مرّر `--force`.
- لمعاينة ما سيحدث دون تعديل: `./install.sh --dry-run` (أو `install.ps1 -WhatIf` على Windows).
- يتحقق من `python3` و`npx`، يأخذ نسخة احتياطية في `~/.zcode-backup-<timestamp>`،
  ينسخ الملفات، ثم يدمج القوالب بمسارات Linux/macOS (`npx` مباشرة بدل `cmd /c npx`).
- للتراجع: `./uninstall.sh` (أو `--backup DIR` لنسخة محددة).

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
   أو من bash/zsh:
   ```bash
   echo '{"tool_input":{"command":"rm -rf /"}}' | python3 ~/.zcode/hooks/block-dangerous.py; echo $?   # 2
   ```
2. **السلوك العام**: افتح محادثة جديدة — يجب أن يلتزم الوكيل بسلوك Elite Mode
   (العربية، خطة قبل التنفيذ، مراجعة، تحقق، صفر تكلفة).
3. **الأوامر**: `/elite`, `/research`, `/review-full`, `/verify`.
4. **الوكلاء**: `elite-architect`, `elite-code-reviewer`, `elite-critic`,
   `elite-debugger`, `elite-researcher`, `elite-security-auditor`, `elite-ui-reviewer`.
5. **المهارات**: 38 مهارة ظاهرة في قائمة المهارات.
6. **MCP**: أدوات `context7`, `memory`, `playwright` تعمل (تحتاج Node.js واتصال إنترنت
   أول مرة لتنزيل الحزم عبر `npx`).
7. **الإعدادات**: `toolSearchMode = auto`، `memoryEnabled = false`،
   عرض التفكير والمهام، والوكلاء في الخلفية.
   (المفاتيح الموجودة مسبقاً في `setting.json` لا تُستبدل — تُملأ الفجوات فقط.)
8. **تأكيد عمل الـhooks داخل ZCode**: بعد إعادة تشغيل التطبيق نفّذ أمراً تجريبياً
   أو اطّلع على سجل الـhooks — يجب أن يظهر `elite-guard: checking command`.
   هذا الاختبار لا يمكن أتمتته في CI.
9. تأكد أن `%USERPROFILE%\.zcode\cli\config.json` لا يحتوي أي مسار من جهاز المصدر.

## البنية

```
zcode-elite-dotfiles/
├── install.ps1 / uninstall.ps1   # Windows 11 (يدعم -WhatIf)
├── install.sh  / uninstall.sh    # Linux / macOS (يدعم --dry-run)
├── LICENSE                       # MIT
├── ATTRIBUTION.md / THIRD_PARTY_LICENSES/   # تراخيص المهارات الخارجية
├── SECURITY.md / CONTRIBUTING.md / CODE_OF_CONDUCT.md / SUPPORT.md / CHANGELOG.md
├── .github/
│   ├── workflows/validate.yml    # CI: lint + tests + E2E (Linux/Windows) + gitleaks
│   ├── workflows/scorecard.yml   # OpenSSF Scorecard
│   ├── dependabot.yml            # تحديث Actions تلقائياً
│   ├── ISSUE_TEMPLATE/ + PULL_REQUEST_TEMPLATE.md
├── templates/
│   ├── cli.config.template.json   # MCP (حزم مثبّتة الإصدار) + hooks + plugins
│   └── setting.template.json      # مفاتيح تفضيلات عامة (تُملأ الفجوات فقط)
├── scripts/apply.py              # دمج القوالب (cross-platform، يحافظ على hooks الموجودة)
├── tests/                        # اختبارات hooks و apply.py (unittest)
└── zcode/
    ├── AGENTS.md               # السلوك العام (Elite Mode)
    ├── agents/                 # 7 وكلاء فرعيين
    ├── commands/               # 4 أوامر
    ├── hooks/                  # block-dangerous.py + format-on-edit.py
    └── skills/                 # 38 مهارة (مجلدات حقيقية)
```

## ما لا يُنقل (مقصود)

- **الأسرار**: `credentials.json`, `provider_config.json`, `v2/config.json` (مفاتيح API)،
  `certs/*.key`، أي `apiKey`.
- **بيانات المستخدم**: `memory/MEMORY.md`, `memory.json`, `workspace/`، الجلسات
  (`cli/agents/`, `cli/db/`)، السجلات، الكاش، النسخ الاحتياطية.
- **الإضافات**: لا تُنسخ ملفاتها (364MB كاش) — تُثبّت من Marketplace.
- **المشاريع**: أي مسار خاص بجهاز المصدر.

## الترخيص والمراجع

- السكربتات والإعدادات والأوامر والوكلاء: عمل أصلي بترخيص [MIT](LICENSE).
- المهارات (38): 32 منسوخة من مستودعات مفتوحة المصدر (القائمة في [ATTRIBUTION.md](ATTRIBUTION.md) ونصوص التراخيص كاملة في [THIRD_PARTY_LICENSES/](THIRD_PARTY_LICENSES/)) + 6 مهارات أصلية (`deep-research`, `verification-gate`, `elite-ui-standards`, `elite-zero-cost`, `elite-guardrails`, `elite-runtime-policy`).
- `vercel-react-best-practices` أُزيلت لأن مستودعها الأصلي بلا ترخيص يسمح بإعادة التوزيع.
- المساهمة: [CONTRIBUTING.md](CONTRIBUTING.md) | السلوك: [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) | الدعم: [SUPPORT.md](SUPPORT.md) | الإبلاغ عن ثغرة: [SECURITY.md](SECURITY.md) | التغييرات: [CHANGELOG.md](CHANGELOG.md).

## ملاحظات Windows

- **Symlinks**: مهارات المصدر كانت 25 منها روابط رمزية إلى `~/.agents/skills`؛
  هنا نُسخت كمجلدات حقيقية لتعمل على Windows دون صلاحيات خاصة.
- **Hooks**: `block-dangerous.py` يغطي أوامر bash الشائعة (rm، force-push، reset --hard، clean -f، dd، curl|sudo sh، find / -delete) **وأوامر PowerShell التدميرية** (`Remove-Item -Recurse` على الجذر/المنزل/الإعدادات، `Format-Volume`، `Stop-Computer`). إنه حارس regex/heuristic وليس محلل shell — الأوامر المُشوّشة قد تتجاوزه. `onError: deny` يعني أن غياب Python يعطّل أداة Bash — لذلك المثبّت يتحقق من Python قبل تفعيل الـhooks.
- **متصفح Playwright**: شغّل `npx playwright install chromium` مرة واحدة لتشغيل أدوات المتصفح.
- **MCP**: يُشغَّل عبر `cmd /c npx -y <package>` بدل مسارات Node المطلقة.
- **الإضافات الخاصة بالنظام** (computer-use, android-emulator, ios-simulator, zcode-cua)
  لم تكن مفعّلة على جهاز المصدر ولا تُثبّت هنا.

## التحديث / إعادة التثبيت

شغّل `install.ps1` مرة أخرى — آمن ومتكرر (idempotent)، ويأخذ نسخة احتياطية جديدة
قبل الدمج.

## التراجع

```powershell
# Windows
powershell -ExecutionPolicy Bypass -File .\uninstall.ps1
# أو لنسخة محددة:
powershell -ExecutionPolicy Bypass -File .\uninstall.ps1 -BackupDir "$env:USERPROFILE\.zcode-backup-20261227-120000"
```

```bash
# Linux / macOS
./uninstall.sh
# أو لنسخة محددة:
./uninstall.sh --backup ~/.zcode-backup-20261227-120000
```
