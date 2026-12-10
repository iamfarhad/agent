# فریم‌ورک تیم حرفه‌ای Agent و Skill — نسخه V5.1.2

[English](README.md) | [نصب کامل](docs/INSTALL.md) | [Runtime و کنترل‌های اجرایی](docs/RUNTIME.md) | [طراحی، Figma و تصویرسازی](docs/DESIGN.md) | [معماری و DBA](docs/ARCHITECTURE.md) | [استفاده](docs/USAGE.md) | [Desktop و Cursor](docs/INTERFACES.md) | [پرامپت‌های آماده](prompts/workflows/README.md) | [گزارش بازبینی 5.1.1](docs/REVIEW-5.1.1.md)

V5 مستقل از پروژه است و علاوه بر پرامپت و قالب‌های تخصصی، هسته اجرایی قابل نصب با Python و SQLite دارد. قدرت مدل عمداً کاهش داده نمی‌شود؛ بهینه‌سازی از طریق کاهش Context تکراری، استفاده هدفمند از ابزارها، Skillهای تخصصی، کد ساده و ارزیابی واقعی انجام می‌شود. دسترسی پژوهش و ابزارهای مهندسی در چارچوب مجوز واقعی پروژه حفظ می‌شود. کنترل‌ها برای اعتبار تصمیمات، عملیات خارج از اختیار، تغییر خودسرانه طراحی و نتایج تأییدنشده هستند.

## نصب سریع

ابتدا Git، Python 3.10+ و [Claude Code](https://code.claude.com/docs/en/setup) را از منبع معتبر نصب کنید. در مک، لینوکس یا WSL:

```bash
git clone https://github.com/iamfarhad/agent.git ~/agent-framework
cd ~/agent-framework
python3 -m venv ~/.venvs/agent-team-v5
source ~/.venvs/agent-team-v5/bin/activate
python -m pip install './runtime[test]'
bash scripts/check.sh
agentctl --version

PROJECT="$HOME/path/to/your/project"
bash scripts/bootstrap.sh --check "$PROJECT"
bash scripts/bootstrap.sh --profile auto "$PROJECT"
```

مسیر پروژه واقعی را جایگزین کنید. ریپوی فریم‌ورک خارج از پروژه مقصد باشد. Claude در Plan Mode باز می‌شود؛ ابتدا برنامه و دسترسی‌ها را بررسی کنید. کلیدهای امضا و policy واقعی را در محیط مورد اعتماد اپراتور مطابق [راهنمای Runtime](docs/RUNTIME.md) بسازید. اسکریپت خودش مجوز یا Push نمی‌دهد. پس از تأیید برنامه، تعریف ایجنت‌ها و Skillهای پروژه ساخته می‌شود؛ اجرای واقعی ارزیابی و تنظیم Hookها و MCP طبق مستندات ضروری است. نصب صرفاً پرامپت نیست، اما خودکار بودن کامل کل فرایند یا آماده‌بودن تیم بدون تست واقعی ادعا نمی‌شود.

## شروع پروژه از صفر (Greenfield)

```bash
mkdir -p ~/Projects/my-product
cd ~/Projects/my-product
git init
bash ~/agent-framework/scripts/bootstrap.sh --profile auto "$(pwd)"
```

پوشه واقعاً خالی و بدون Commit به‌صورت خودکار Greenfield تشخیص داده می‌شود. در پروژه‌ای که فایل دارد ولی عمداً از صفر شروع می‌کنید، `--workflow greenfield` را صریحاً اضافه کنید. پیش از انتخاب تکنولوژی و طراحی، Orchestrator درباره محصول، مدل کسب‌وکار، کاربران، نیازمندی‌ها و محدودیت‌ها سؤال می‌پرسد. ابتدا نصب تیم را تأیید کنید، سپس مرحله‌های ساخت محصول را جداگانه تأیید کنید.

## استفاده در Claude Desktop و Cursor

یک بار تیم را روی پروژه واقعی نصب کنید؛ پس از نصب، Claude Desktop در تب Code و افزونه رسمی Claude Code در Cursor یا VS Code می‌توانند همان فایل‌های پروژه (`CLAUDE.md` و `.claude/agents/` و `.claude/skills/`) را در جلسه محلی بخوانند. پروژه را از ریشه صحیح باز کنید؛ برای نصب اولیه Worktree جداگانه را خاموش نگه دارید. Agent داخلی Cursor و Chat معمولی Claude جایگزین Claude Code نیستند.

برای آغاز نصب در پنل گرافیکی به جای CLI:

```bash
cd ~/agent-framework
PROJECT="$HOME/path/to/your/project"
bash scripts/bootstrap.sh --prompt-only --profile auto "$PROJECT" | pbcopy
```

در مک، متن تولیدشده در Clipboard قرار می‌گیرد. همان پروژه را در محیط Code باز کنید، Plan Mode را انتخاب کنید و دسترسی خواندن پوشه فریم‌ورک را از مسیر رسمی همان محیط بدهید؛ سپس متن را Paste کنید. این فرمان به CLI کلاد نیاز ندارد و خودش نصب را انجام نمی‌دهد. برای محیط‌های دیگر خروجی را بدون `pbcopy` کپی کنید. نسخه موتور GUI، MCP، Python، Hook و سیاست‌های واقعی باید جداگانه بررسی شوند. [راهنمای کامل نصب در محیط‌های مختلف](docs/INTERFACES.md).

## کارهای روزمره بدون پرامپت بلند

پس از نصب واقعی تیم، از مسیرهای آماده استفاده کنید:

```bash
bash ~/agent-framework/scripts/bootstrap.sh --workflow feature "$PROJECT"
bash ~/agent-framework/scripts/bootstrap.sh --workflow redesign "$PROJECT"
bash ~/agent-framework/scripts/bootstrap.sh --workflow bugfix "$PROJECT"
bash ~/agent-framework/scripts/bootstrap.sh --workflow review "$PROJECT"
bash ~/agent-framework/scripts/bootstrap.sh --workflow evaluate "$PROJECT"
```

در پنل Desktop/Cursor هم کافی است بگویید «با Workflow feature این قابلیت را اضافه کن» یا «با Workflow evaluate تیم را ارزیابی کن». نصب باید مسیر مستندات Workflowهای پروژه را در `CLAUDE.md` مشخص کند. این دستورها صرفاً مسیر کار را انتخاب می‌کنند، نه مجوز انتشار یا اقدام حساس. برای پروژه نصب‌شده لازم نیست هر بار کل مستر پرامپت یا تمام ایجنت‌ها بارگذاری شوند. [فهرست پرامپت‌ها](prompts/workflows/README.md).

## پروفایل‌ها

`auto` تشخیص خودکار؛ `core` تیم اصلی؛ `full` تیم جامع مرتبط؛ `fintech` مالی؛ `growth` رشد؛ `enterprise` سازمانی؛ `ecommerce` فروشگاه؛ `saas` سرویس اشتراکی؛ `mobile` موبایل؛ `library` کتابخانه. می‌توانید پروفایل‌های صریح را ترکیب کنید:

```bash
bash ~/agent-framework/scripts/bootstrap.sh --profile saas,growth,fintech "$PROJECT"
```

فقط نقش‌های موردنیاز فعال می‌شوند؛ شکاف تخصصی با ابزار، اسکریپت، Skill یا Agent مناسب پوشش داده می‌شود. هیچ سقف مصنوعی برای قدرت مدل وجود ندارد. مدل، Effort و بودجه متناسب با ریسک و نتایج تست انتخاب می‌شوند؛ بودجه ثبت‌شده به‌تنهایی سقف قطعی ارائه‌دهنده مدل نیست.

## تخصص و کیفیت

- دانش به‌روز بر اساس نسخه واقعی و منابع معتبر در تاریخ اجرا؛ شامل سال ۲۰۲۷ و بعد از آن. TTL و نسخه منابع در Runtime بررسی می‌شوند؛ دانش آینده جعل نمی‌شود.
- ارزیابی Senior و Principal با روبریک ۱۰۰ امتیازی، سناریوهای مستقل، آزمون پنهان، ارزیابی هماهنگی و مقایسه Skill با/بدون آن. شرط امنیت و صحت مستقل است.
- Senior Software Architect: طراحی System Design از نیاز بیزینس، سؤال‌های هدفمند، انتخاب معماری و تکنولوژی، ADR و تحویل به Engineering Lead. در شروع پروژه، فیچر جدید و بازطراحی فراخوانی می‌شود؛ اگر معماری موجود کافی باشد فقط بررسی سازگاری انجام می‌دهد.
- DBA Lead: طراحی ERD و Schema، ایندکس، تراکنش، Query Plan، Migration و بهینه‌سازی CPU/RAM/I/O و بازیابی داده. فقط در صورت تأثیر بر دیتابیس فراخوانی می‌شود.
- Software Engineer Lead: کد خوانا، کوچک، قابل نگهداری و توسعه، قابل تست، بهینه برای CPU/RAM/I/O، SOLID برای شی‌گرایی، KISS/YAGNI/DRY بدون Over-engineering. تعداد خط و توکن نباید کیفیت، امنیت، تست یا پرفورمنس را قربانی کند.
- Design Lead: دیسکاوری، UX/UI حرفه‌ای و متمایز، تسلط بر Figma MCP و Figwright، تصویرسازی حرفه‌ای و مناسب برند، بررسی واقعی طرح و خروجی. ترتیب اجباری Brand Book و سبک تصویرسازی، Design System و کتابخانه دارایی‌ها، Components، Storybook و سپس صفحات. هر تغییر مشترک ابتدا در پایه مربوطه تأیید و اصلاح می‌شود؛ فرانت حق تغییر خودسرانه ندارد.
- هماهنگی با قراردادهای نوع‌دار و Blackboard، حل تعارض طبق اختیار، کنترل وابستگی‌ها، Retry محدود، جلوگیری از اجرای دوباره ناامن، شواهد و تأییدیه امضاشده، نسخه‌بندی و Trace بدون متن محرمانه.

## اجرای امن و قدرتمند

حالت Observe اولیه فقط ثبت می‌کند. پس از بررسی سازگاری Claude Code نسخه 2.1.332 یا جدیدتر و تست منفی، Governed Hooks می‌توانند عملیات ثبت‌شده را کنترل کنند. برای ایزوله‌سازی واقعی باید مجوزهای مؤثر Claude، Sandbox/VM/Container و حفاظت مستقل کلیدها و state را تنظیم و تست کنید. Hook محلی یا پوشه خارج از ریپو به‌تنهایی Sandbox نیست. هسته اجرایی جلوی تخطی‌هایی را می‌گیرد که واقعاً از مسیر آن کنترل می‌شوند؛ نمی‌تواند کیفیت بصری، اعتبار معنایی منبع یا رفتار همه ابزارهای خارجی را صرفاً با Hash تضمین کند. [راهنمای کامل](docs/RUNTIME.md).

آزمون‌های آفلاین کد Runtime و Launcher از آزمون واقعی مدل جدا هستند. هر Agent و Skill باید در پروژه مقصد با داده مصنوعی و ابزار واقعی ارزیابی شود؛ تا قبل از اجرای تمام موارد اجباری، وضعیت READY اعلام نشود. انتشار، عملیات مالی یا Production و هزینه‌های بیرونی نیازمند مجوز جداگانه هستند.

## ارتقا به 5.1.2

نسخه 5.1.2 پرامپت‌ها و Launcher را تکمیل می‌کند؛ منطق کنترل اجرایی تغییر نکرده اما نسخه Runtime برای هماهنگی Manifest به 5.1.2 رسیده است. پس از دریافت نسخه جدید، بسته Python را مجدداً نصب و برنامه مهاجرت مسیرهای Workflow و Manifest را در پروژه تأیید کنید.


ابتدا اجرای عامل‌ها را متوقف و عملیات نیمه‌کاره را در Runtime قبلی تعیین تکلیف کنید. از state مورد اعتماد نسخه پشتیبان بگیرید. فریم‌ورک و بسته Python را به‌روز کنید، `bash scripts/check.sh` را اجرا کنید و برنامه مهاجرت و ارزیابی مجدد پروژه را تأیید کنید. Manifest و گواهی نسخه قدیمی را به‌عنوان تأیید نسخه جدید استفاده نکنید. اصلاحات نسخه 5.1.1 در کنترل وابستگی، هزینه، بازیابی، اعتبار ارزیابی و نصب حفظ شده‌اند. نسخه 5.1.2 نیز قدرت تحلیل مدل را کاهش نمی‌دهد.
