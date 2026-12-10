# فریم‌ورک تیم حرفه‌ای Agent و Skill — نسخه V4

[English README](README.md) | [پرامپت اصلی](prompts/AI-Agent-Team-Framework-v4.md) | [پروفایل‌ها](prompts/profiles.md) | [استاندارد تخصص و دانش به‌روز](prompts/expertise.md) | [نصب کامل](docs/INSTALL.md)

این فریم‌ورک مستقل از پروژه، زبان برنامه‌نویسی و حوزه کسب‌وکار است. Claude Code ابتدا پروژه واقعی را بررسی می‌کند و متناسب با نیاز آن، ایجنت‌ها و Skillهای حرفه‌ای می‌سازد. قرار نیست برای هر پروژه همه نقش‌ها نصب شوند یا برای هر تسک تمام ایجنت‌ها فعال شوند.

تمام نقش‌ها و Skillها باید استاندارد تخصصی سطح Lead/Principal، تفکر سیستمی، تحلیل ریسک، تصمیم‌گیری مبتنی بر شواهد، کنترل کیفیت و مدیریت هزینه را داشته باشند. دانش به‌روز باید از منابع معتبر در تاریخ واقعی اجرا، از جمله سال ۲۰۲۷ و بعد از آن، تأیید شود؛ پرامپت به‌تنهایی دانش آینده یا تضمین تخصص ایجاد نمی‌کند. ارزیابی عملی الزامی است.

**این ریپو یک پرامپت راه‌اندازی و Launcher است، نه پلاگین آماده یا تیم از قبل نصب‌شده.** تیم اختصاصی در پروژه مقصد ساخته و ارزیابی می‌شود.

## نصب Claude Code

روش مناسب را از [مستندات رسمی](https://code.claude.com/docs/en/setup) انتخاب کنید. در مک، لینوکس و WSL:

```bash
curl -fsSL https://claude.ai/install.sh | bash
```

یا در مک:

```bash
brew install --cask claude-code
```

در Windows PowerShell:

```powershell
irm https://claude.ai/install.ps1 | iex
```

یا:

```powershell
winget install Anthropic.ClaudeCode
```

ابتدا منبع و روش نصب رسمی را بررسی کنید. بعد از نصب ترمینال جدید باز کنید، Git و Claude Code را بررسی کنید و با حساب مجاز وارد شوید.

```bash
git --version
claude --version
```

## نصب سریع در پروژه (مک، لینوکس، WSL)

```bash
git clone https://github.com/iamfarhad/agent.git ~/agent-framework

PROJECT="$HOME/path/to/your/project"

bash ~/agent-framework/scripts/bootstrap.sh --check "$PROJECT"
bash ~/agent-framework/scripts/bootstrap.sh "$PROJECT"
```

مسیر PROJECT را به مسیر واقعی پروژه خود تغییر دهید. ریپوی فریم‌ورک باید خارج از پروژه مقصد باشد. پروژه Git جدید بدون کامیت یا remote نیز قابل بررسی است. اسکریپت فقط پیش‌نیازها را بررسی و Claude Code را در Plan Mode باز می‌کند؛ خودش فایل پروژه، دسترسی‌ها یا Git را تغییر نمی‌دهد.

## انتخاب پروفایل

| پروفایل | کاربرد |
| --- | --- |
| auto | تشخیص خودکار نیاز پروژه (پیش‌فرض) |
| core | تیم اصلی محصول/توسعه/Review |
| full | تیم کامل متناسب با نیاز واقعی |
| fintech | عملیات مالی، ریسک، امنیت و مدل اقتصادی |
| growth | مارکتینگ، محتوا، سئو و شبکه اجتماعی |
| enterprise | معماری سازمانی، DevOps، QA و امنیت |
| ecommerce | فروشگاه، خرید، پرداخت، موجودی و نرخ تبدیل |
| saas | اشتراک، Tenant، فعال‌سازی و نگهداشت |
| mobile | توسعه و طراحی موبایل |
| library | کتابخانه، API، سازگاری و مستندات |

```bash
bash ~/agent-framework/scripts/bootstrap.sh --profile saas,growth,fintech "$PROJECT"
```

پروفایل‌ها پیشنهادی و ترکیبی هستند؛ Claude باید تناسب آن‌ها با پروژه را بررسی کند. اگر پروژه UI دارد، مرجع طراحی اجباری است. حتی یک تغییر دکمه، رنگ، متن یا رفتار باید تأیید نقش‌های مربوط را داشته باشد. Frontend/Mobile/Full-stack حق تغییر خودسرانه طراحی ندارد. استفاده مجدد از طرح دقیقاً تأییدشده نیاز به تأیید تکراری ندارد.

## تأیید برنامه و ساخت تیم

پس از Discovery اولیه، برنامه پیشنهادی، نقش‌ها، Skillها، دسترسی‌ها، منابع دانش و آزمون‌ها را بررسی کنید. اگر موافق هستید، دستور زیر را بدهید:

```text
Approve the reviewed local V4 bootstrap plan. Implement the selected
project-scoped agents and skills. Meet the senior expertise and verified
current-knowledge standard for every agent and skill. Preserve existing
work and policies. Run actual safe evaluations and report evidence and
limitations. Stop before any push, protected branch integration, production,
external publication/contact or spending; ask for separate authorization.
```

دسترسی‌ها را محدود و تغییرات موردنظر را تأیید کنید. از bypass یا دسترسی نامحدود استفاده نکنید. اگر تست ضروری شکست خورد یا اجرا نشد، تیم READY نیست.

## نصب دستی در Windows، Cursor، VS Code یا Desktop

در PowerShell:

```powershell
git clone https://github.com/iamfarhad/agent.git "$HOME\agent-framework"
Set-Location "$HOME\path\to\your\project"
claude --permission-mode plan --add-dir "$HOME\agent-framework\prompts"
```

مسیرها را تنظیم کنید. در Claude Code درخواست کنید هر چهار فایل AI-Agent-Team-Framework-v4.md، profiles.md، expertise.md و evaluations.md را کامل بخواند، پروژه را بررسی و برنامه نصب ارائه کند؛ قبل از تأیید شما فایل‌ها را تغییر ندهد. در IDE از CLI یا افزونه رسمی Claude Code استفاده کنید. در Desktop از جلسه محلی Code با دسترسی واقعی پروژه استفاده کنید؛ چت عادی یا Cloud الزاماً دسترسی به فایل، MCP و CI محلی ندارد. برای پروژه غیر Git از روش دستی با برنامه local-only استفاده کنید.

## MCP و منابع دانش

```bash
claude mcp list
```

داخل Claude از /mcp و /doctor در صورت پشتیبانی نسخه نصب‌شده استفاده کنید. هیچ MCP یا کلید محرمانه‌ای همراه فریم‌ورک نصب نمی‌شود. از تنظیمات معتبر پروژه و [راهنمای رسمی MCP](https://code.claude.com/docs/en/mcp) استفاده کنید. منابع تخصصی و نسخه واقعی ابزار باید در تاریخ اجرا بررسی شوند؛ اگر اطلاعات یا ابزار لازم موجود نیست، Claude باید محدودیت را صریح گزارش دهد. به‌روزرسانی خودکار مدل، نصب Skill خارجی و تغییر مجوز بدون بررسی ممنوع است.

## بررسی نصب و استفاده

ایجنت‌ها در .claude/agents و Skillها در .claude/skills پروژه مقصد ایجاد یا تکمیل می‌شوند. راهنمای مسیریابی، اختیارات، پروفایل، منابع و نتایج واقعی ارزیابی در مستندات پروژه ثبت می‌شوند. جلسه تازه‌ای در ریشه پروژه باز کنید؛ از Claude بخواهید ایجنت‌ها و Skillها را واقعاً فراخوانی کند. صرف وجود فایل کافی نیست.

نمونه دستور روزانه:

```text
برای این قابلیت ابتدا Discovery انجام بده و منابع معتبر و نسخه‌های واقعی
پروژه را بررسی کن. مدیر محصول PRD و معیار پذیرش را کامل کند. در صورت
نیاز نقش‌های طراحی و کسب‌وکار را درگیر کن. هیچ تغییر طراحی خارج از
تأیید نقش مسئول انجام نشود. پس از پیاده‌سازی تست واقعی و Review مستقل
انجام بده و شواهد و محدودیت‌ها را گزارش کن.
```

برای تسک ساده تنها نقش‌های لازم فراخوانی شوند. کاهش هزینه باید با اندازه‌گیری واقعی و حفظ کیفیت ثابت شود. برای به‌روزرسانی، تغییرات فریم‌ورک و پروژه را جداگانه بررسی کنید؛ Migration کنترل‌شده اجرا کنید و تست‌های لازم را تکرار کنید. برای Rollback فقط تغییرات نصب‌شده و تأییدشده را برگردانید، نه کل .claude.

تست آفلاین Launcher (بدون فراخوانی مدل):

```bash
bash ~/agent-framework/scripts/test-bootstrap.sh
```

این تست با Claude شبیه‌سازی‌شده است؛ دانش تخصصی، عملکرد ایجنت‌ها، MCP، محدودیت دسترسی و کیفیت واقعی فقط در پروژه مقصد قابل ارزیابی است.

[نصب کامل و رفع خطا](docs/INSTALL.md) | [استفاده و نگهداری](docs/USAGE.md) | [معیارهای ارزیابی](prompts/evaluations.md)
