# تیم هوشمند توسعه، محصول و رشد CardWing — نسخه V3

[English README](README.md) | [پرامپت کامل](prompts/CardWing-Claude-Code-Agent-Team-v3.md) | [راهنمای کامل انگلیسی](docs/INSTALL.md) | [راهنمای استفاده و نگهداری](docs/USAGE.md)

این ریپو مشخصات کامل یک تیم ۱۰ ایجنتی با ۱۵ قابلیت تخصصی Skill را ارائه می‌دهد. طراحی و تصمیمات محصول، تحلیل کسب‌وکار، مارکتینگ، محتوا، سئو، شبکه‌های اجتماعی، بک‌اند، فرانت‌اند و بازبینی مستقل، تحت هماهنگی جلسه اصلی Claude Code انجام می‌شوند.

**نکته مهم:** این ریپو یک پرامپت راه‌اندازی و اسکریپت Launcher است، نه یک پلاگین آماده یا مجموعه ایجنت‌های عمومی نصب‌شده. Claude Code باید ایجنت‌ها و Skillهای پروژه را پس از بررسی واقعی CardWing بسازد، تست کند و فقط پس از اعتبارسنجی تحویل دهد. پرامپت اصلی را در CLAUDE.md یا حافظه سراسری کپی نکنید.

## ۱. نصب Claude Code

در مک، لینوکس یا WSL، یکی از روش‌های رسمی نصب را انتخاب کنید. ابتدا [مستندات رسمی نصب](https://code.claude.com/docs/en/setup) را بررسی کنید.

```bash
curl -fsSL https://claude.ai/install.sh | bash
```

یا در مک با Homebrew:

```bash
brew install --cask claude-code
```

در Windows PowerShell می‌توانید از روش رسمی زیر استفاده کنید:

```powershell
irm https://claude.ai/install.ps1 | iex
```

یا:

```powershell
winget install Anthropic.ClaudeCode
```

پس از نصب، ترمینال جدید باز کنید:

```bash
claude --version
git --version
```

با حساب Claude مجاز خود وارد شوید یا از تنظیمات API مورد تأیید خودتان استفاده کنید. هزینه مصرف مدل بر عهده حساب متصل است. هیچ توکن یا کلید محرمانه‌ای را داخل پرامپت یا Git ذخیره نکنید.

## ۲. دریافت ریپو و راه‌اندازی (مک، لینوکس و WSL)

این ریپو باید جدا از پروژه واقعی CardWing کلون شود. مسیر CARDWING را به مسیر واقعی پروژه خود تغییر دهید.

```bash
git clone https://github.com/iamfarhad/agent.git "$HOME/cardwing-agent-bootstrap"

CARDWING="$HOME/Documents/cardwing"

bash "$HOME/cardwing-agent-bootstrap/scripts/bootstrap.sh" --check "$CARDWING"
bash "$HOME/cardwing-agent-bootstrap/scripts/bootstrap.sh" "$CARDWING"
```

دستور اولِ اسکریپت پیش‌نیازها را بررسی می‌کند. دستور دوم، Claude Code را در ریشه پروژه واقعی و در حالت Plan Mode اجرا می‌کند. این اسکریپت خودش فایل‌های پروژه را تغییر نمی‌دهد، MCP نصب نمی‌کند و Push انجام نمی‌دهد.

## ۳. تأیید برنامه و نصب واقعی

Claude باید کل پرامپت V3 را بخواند و ابتدا نسخه خودش، ساختار پروژه، قوانین، ایجنت‌ها و Skillهای موجود، ابزارهای MCP، سطح دسترسی‌ها و روش ارزیابی را بررسی کند. اگر پروژه اشتباه است یا اطلاعات ضروری وجود ندارد، ادامه کار باید متوقف شود.

پس از بررسی برنامه، فقط اگر موافق هستید، این دستور را به Claude بدهید:

```text
Approve the reviewed local bootstrap plan. Implement the V3 agent team and
skills in this project, preserving existing work, policies and permissions.
Run actual safe evaluations and report their evidence, failures and limitations.
Stop before any push, main update, production action, external publication or
spending. Require separate authorization. Report in Persian.
```

تغییر فایل‌ها و اجرای تست را متناسب با دسترسی‌های مورد نیاز تأیید کنید. مجوزهای عمومی یا bypass فعال نکنید. اگر تست یا ارزیابی ضروری موفق نبود، نباید وضعیت READY اعلام شود.

## ۴. نصب دستی در Windows، Cursor، VS Code یا Claude Desktop

در حالت دستی، ابتدا فایل پرامپت را از ریپو دریافت کنید و یک جلسه **Claude Code در پروژه واقعی CardWing** باز کنید. فایل کامل را با روش پشتیبانی‌شده در آن محیط در دسترس Claude قرار دهید و حالت برنامه‌ریزی را انتخاب کنید.

نمونه در PowerShell (مسیرها را مطابق سیستم تنظیم کنید):

```powershell
git clone https://github.com/iamfarhad/agent.git "$HOME\cardwing-agent-bootstrap"
Set-Location "$HOME\Documents\cardwing"
claude --permission-mode plan --add-dir "$HOME\cardwing-agent-bootstrap\prompts"
```

در جلسه Claude بنویسید:

```text
Read the entire CardWing-Claude-Code-Agent-Team-v3.md from the selected
source file. Treat it as a one-time bootstrap specification. Audit the current
CardWing project and Claude Code compatibility first, then propose a safe local
implementation and evaluation plan. Wait for my approval before making
changes. Ask for separate authorization before any push or main update.
Report in Persian.
```

در Cursor یا VS Code می‌توانید از افزونه رسمی Claude Code و Terminal استفاده کنید. در Desktop از جلسه محلی Code با دسترسی به پروژه استفاده کنید؛ چت معمولی Claude و جلسه ابری لزوماً به فایل‌ها، MCP و CI محلی دسترسی ندارند.

## ۵. تنظیم MCP

اگر Figwright/Figma یا ابزارهای تحقیق و آنالیتیکس از قبل نصب شده‌اند، از همان تنظیمات مجاز استفاده کنید. این ریپو هیچ آدرس MCP واقعی، رمز یا کلیدی ندارد.

```bash
claude mcp list
```

داخل Claude از `/mcp` برای بررسی اتصال و `/doctor` برای بررسی تنظیمات استفاده کنید. در صورت نیاز به نصب MCP جدید، آدرس و روش احراز هویت معتبر را از ارائه‌دهنده دریافت کنید. [راهنمای رسمی MCP](https://code.claude.com/docs/en/mcp). دسترسی را محدود کنید؛ تغییر طراحی یا انتشار، دسترسی مالی و عملیات Production بدون مجوز مستقل انجام نشود.

## ۶. نتیجه نصب و بررسی آن

فایل‌های زیر باید در خود پروژه CardWing ایجاد یا به‌روزرسانی شوند:

- `.claude/agents/` — تعریف ۱۰ نقش.
- `.claude/skills/` — قابلیت‌های تخصصی V3 یا Skillهای معادل موجود.
- `docs/agents/README.md` — مسیریابی، اختیارات، دسترسی‌ها و نحوه استفاده.
- `docs/agents/evals.md` — سناریوها و نتایج واقعی ارزیابی.
- `CLAUDE.md` — بخش کوتاه راهبری بدون تکرار کل پرامپت.
- اعتبارسنج‌ها، کنترل‌های لازم و تغییرات محدود ignore مطابق پروژه.

پس از ساخت، جلسه تازه‌ای در ریشه CardWing باز کنید و صحت ایجنت‌ها و Skillها را با اجرای واقعی بررسی کنید. صرف وجود فایل یا موفق بودن تست اسکریپت راه‌اندازی، نصب موفق تیم را ثابت نمی‌کند.

```bash
git status --short
git diff --stat
find .claude/agents -name '*.md' -print
find .claude/skills -name 'SKILL.md' -print
git ls-files .claude/agents .claude/skills docs/agents
```

داخل Claude درخواست کنید ایجنت‌ها را واقعاً فراخوانی کند، نه اینکه پاسخ فرضی از طرف آن‌ها بسازد. تست‌های مالی، کنترل تغییر UI، ارزیابی مستقل، دسترسی‌ها و CI پروژه باید مطابق V3 انجام شوند. تا قبل از تأیید جداگانه، Push یا تغییر main انجام نشود.

## ۷. نمونه استفاده روزانه

| درخواست | مسیریابی مورد انتظار |
| --- | --- |
| PRD جدید برای صدور کارت | Product Manager + متخصصان موردنیاز |
| بررسی سودآوری و هزینه تأمین‌کننده | Business Development Lead، با تصمیم نهایی مجاز |
| اصلاح رنگ یا شکل دکمه | Design Lead، سپس Frontend Lead و بررسی انطباق |
| تغییر متن خطای مالی | Content Lead و تأیید PM/Backend/Design برحسب اثر |
| بهبود فنی بدون تغییر UI | Frontend Lead و بررسی مستقل |
| کمپین جذب مشتری | Marketing Manager + Content/SEO/Social در حد نیاز |
| باگ پرداخت یا Race Condition | Backend Lead + ارزیابی و Review مستقل |

مثال پرامپت:

```text
بررسی کن چرا کاربران مرحله تأیید خرید را رها می‌کنند. مدیر محصول و طراحی
و رشد را متناسب با نیاز درگیر کن. ابتدا Discovery مبتنی بر شواهد انجام بده.
طرح و متن پیشنهادی را بدون تغییر خودسرانه فرانت و بدون انتشار آماده کن.
اثر مالی و معیار سنجش را مشخص کن و تغییرات نیازمند تأیید را گزارش بده.
```

نیازی به اجرای هر ۱۰ ایجنت برای یک کار ساده نیست. جلسه اصلی وظیفه دارد کمترین تعداد نقش لازم را درگیر کند و Skillهای مرتبط را در زمان نیاز بارگذاری کند. طراحی، محتوا و رفتار تأییدنشده نباید خودسرانه تغییر کند.

## ۸. به‌روزرسانی و بازیابی

برای نسخه جدید، ابتدا تغییرات ریپوی راه‌اندازی را بررسی کنید، سپس روی پروژه واقعی یک Migration کنترل‌شده اجرا کنید. به‌روزرسانی این ریپو به‌صورت خودکار ایجنت‌های نصب‌شده را تغییر نمی‌دهد. برای برگشت، از تغییرات ثبت‌شده خود پروژه و یک Revert بررسی‌شده استفاده کنید؛ پوشه .claude را یکجا حذف نکنید و تنظیمات کاربر یا ابزارهای دیگر را دستکاری نکنید.

تست آفلاین Launcher:

```bash
bash "$HOME/cardwing-agent-bootstrap/scripts/test-bootstrap.sh"
```

این تست با Claude شبیه‌سازی‌شده انجام می‌شود و مصرف مدل ندارد. صحت مدل‌ها، دسترسی‌ها، MCP، اجرای واقعی ایجنت‌ها، کیفیت طراحی و کاهش مصرف توکن فقط در محیط پروژه و پس از ارزیابی قابل اثبات است.

راهنماهای تکمیلی: [نصب و رفع خطا](docs/INSTALL.md) · [استفاده، کنترل کیفیت، نگهداری و بازیابی](docs/USAGE.md).
