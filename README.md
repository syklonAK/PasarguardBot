# PasarguardBot

[![Python](https://img.shields.io/badge/Python-3.14-blue?logo=python&logoColor=white)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-AGPL--3.0-green)](LICENSE)
[![Telethon](https://img.shields.io/badge/Telethon-1.44+-0088cc?logo=telegram)](https://github.com/LonamiWebs/Telethon)
[![Docs](https://img.shields.io/badge/Docs-GitHub%20Pages-blue?logo=github)](https://amirkenzo.github.io/PasarguardBot/)

ربات فروش وی‌پی‌ان روی [پاسارگارد پنل](https://github.com/PasarGuard/pasarguard) — نوشته‌شده با Telethon، SQLAlchemy (async) و Redis.

این ریپو فورک شخصی از [AmirKenzo/PasarguardBot](https://github.com/AmirKenzo/PasarguardBot) است و علاوه بر امکانات اصلی، **سیستم زیرمجموعه‌گیری برای کانفیگ رایگان** را هم دارد.

**[مستندات کامل (فارسی)](https://amirkenzo.github.io/PasarguardBot/)**

## امکانات

- **فروشگاه و سرویس‌ها**: خرید، تمدید، افزایش حجم/زمان، سرویس تست، مدیریت سرویس‌ها به همراه QR و لینک ساب
- **پرداخت**: کیف پول، پرداخت مستقیم، ارز دیجیتال (TRX/TON)، تخفیف و کد تخفیف، پاداش شارژ
- **نمایندگی**: پلن‌های نمایندگی، قیمت‌گذاری و تمدید مخصوص نماینده
- **زیرمجموعه‌گیری**: لینک اختصاصی `?start=ref_<user_id>` برای هر کاربر و کانفیگ رایگان بعد از رسیدن به تعداد دعوت تعیین‌شده توسط ادمین
- **پنل مدیریت**: مدیریت پنل‌ها، پلن‌ها، کاربران، قفل کانال، بکاپ، ارسال همگانی، لاگ‌ها، آمار و سفارشی‌سازی کیبورد/متن‌ها
- **زیرساخت**: چند پنل هم‌زمان، جاب‌های زمان‌بندی‌شده (APScheduler)، وب‌هوک FastAPI، لاگ فایل و کانال تلگرام

## نصب سریع (لینوکس)

اسکریپت نصب، هر دو حالت **Docker** (Redis + MariaDB + phpMyAdmin + ربات) و **Native** (سرویس systemd روی هاست) را پشتیبانی می‌کند:

```bash
bash <(curl -fsSL https://raw.githubusercontent.com/syklonAK/PasarguardBot/main/scripts/pasarguardbot.sh)
```

بعد از نصب، مدیریت با دستور `pasarguardbot` انجام می‌شود:

```bash
pasarguardbot menu        # منوی مدیریت
pasarguardbot status      # وضعیت سرویس‌ها
pasarguardbot logs        # لاگ‌ها
pasarguardbot restart     # ری‌استارت
pasarguardbot update      # آپدیت
```

پورت‌های پیش‌فرض: ربات/FastAPI `6160`، Redis `6161`، MariaDB `6162`، phpMyAdmin `6163`.

## اجرای داکری از روی سورس (بیلد محلی)

اگر نمی‌خواهی ایمیج آماده از GHCR بیاید (مثلاً روی فورک خودت یا وقتی پکیج منتشر نشده)، ایمیج را روی همان سرور بیلد کن:

```bash
git clone https://github.com/syklonAK/PasarguardBot.git /opt/pasarguardbot/src
cd /opt/pasarguardbot/src
PASARGUARDBOT_CONFIG_DIR=/opt/pasarguardbot docker compose \
  --env-file /opt/pasarguardbot/.env \
  -f docker-compose.yml -f docker-compose.build.yml up -d --build
```

برای آپدیت: `git pull` و دوباره همان دستور `up -d --build`. مایگریشن‌ها موقع بالا آمدن کانتینر خودکار اجرا می‌شوند.

## نصب دستی (توسعه)

نیازمندی: Python 3.14 و [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/syklonAK/PasarguardBot.git
cd PasarguardBot
uv sync
cp .env.example .env      # مقادیر را پر کنید (بدون فایل .env ربات بالا نمی‌آید)
uv run alembic upgrade head
uv run main.py            # یا: make run
```

حداقل متغیرهای لازم در `.env`:

| متغیر | توضیح |
| --- | --- |
| `API_ID` / `API_HASH` | از [my.telegram.org/apps](https://my.telegram.org/apps) |
| `BOT_TOKEN` | از [@BotFather](https://t.me/BotFather) |
| `ADMIN_ID` | آیدی عددی ادمین‌ها (با کاما جدا شود) |
| `SQLALCHEMY_DATABASE_URL` | `mysql+asyncmy://…` یا `sqlite+aiosqlite:///./pasarguard.db` |
| `CRYPTO_KEY` | کلید رمزنگاری اطلاعات حساس |
| `REDIS_URL` | پیش‌فرض `redis://localhost:6161` |

بقیه‌ی گزینه‌ها (لاگ، وب‌هوک، شبکه‌های ارز دیجیتال، غیرفعال‌کردن ماژول‌ها و …) در `.env.example` توضیح داده شده‌اند.

## دستورهای Makefile

```bash
make setup-service     # نصب کامل: وابستگی‌ها + سرویس systemd + اجرا
make run               # اجرای فورگراند
make restart-service   # ری‌استارت سرویس
make logs-service      # لاگ journald
make logs-app          # لاگ ./logs/app.log
make clean             # پاک‌سازی کش‌ها
```

فهرست کامل: `make help`

## زیرمجموعه‌گیری (کانفیگ رایگان)

- هر کاربر از دکمه **«👥 زیرمجموعه گیری»** لینک اختصاصی خودش (`https://t.me/<bot>?start=ref_<user_id>`) را می‌گیرد.
- دعوت فقط زمانی شمرده می‌شود که کاربر **جدید** باشد و از **قفل کانال** عبور کند؛ self-referral و دعوت تکراری شمرده نمی‌شود.
- بعد از رسیدن به آستانه، کانفیگ رایگان از همان مسیر سرویس تست ساخته می‌شود و در «سرویس های من» و لاگ‌ها دیده می‌شود.
- تنظیمات از پنل مدیریت → **«👥 مدیریت زیرمجموعه گیری»**: فعال/غیرفعال، تعداد دعوت لازم، پنل جایزه، حجم و مدت کانفیگ (`0` = استفاده از تنظیمات تست همان پنل) و سقف تعداد جایزه.

> بعد از آپدیت، حتماً `alembic upgrade head` اجرا شود (migration `a1c7f4e2b9d3`).

## ساختار پروژه

```
app/
├── db/           # مدل‌ها، CRUD و migration های Alembic
├── services/     # منطق کاری: پنل‌ها، صورتحساب، سرویس‌ها، نمایندگی، زیرمجموعه‌گیری
├── telegram/     # هندلرهای ربات (user/ و admin/) و کیبوردها
├── jobs/         # جاب‌های زمان‌بندی‌شده (APScheduler)
├── routers/      # وب‌هوک‌های FastAPI
└── logger/       # پیکربندی لاگ
docs/             # مستندات (Fumadocs)
scripts/          # اسکریپت نصب و نگهداری
```

## لایسنس

[GNU AGPL-3.0](LICENSE)
