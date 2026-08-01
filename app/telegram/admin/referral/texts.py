"""Text templates for the admin referral settings flow."""

from __future__ import annotations

from app.services.referral import ReferralConfig

NUMERIC_ONLY = "⛔️ فقط عدد ارسال کنید."
POSITIVE_NUMBER_ONLY = "⛔️ عدد باید بزرگ‌تر از صفر باشد."
SAVED = "✅ تنظیمات ذخیره شد."
PANEL_LIST_EMPTY = "هیچ پنلی ثبت نشده است. ابتدا از «📚 منوی پنل ها» یک پنل اضافه کنید."

REQUIRED_INVITES_PROMPT = "👥 چند زیرمجموعه برای دریافت یک کانفیگ رایگان لازم است؟ (فقط عدد)"
VOLUME_PROMPT = "📥 حجم کانفیگ رایگان به گیگابایت را بفرستید (`0` = استفاده از حجم تست همان پنل)."
DAYS_PROMPT = "⏰ مدت کانفیگ رایگان به روز را بفرستید (`0` = استفاده از مدت تست همان پنل)."
MAX_REWARDS_PROMPT = "📦 حداکثر تعداد کانفیگ رایگان برای هر کاربر را بفرستید (`0` = نامحدود)."


def _panel_label(config: ReferralConfig, panel_name: str | None) -> str:
    if not config.panel_id:
        return "تنظیم نشده"
    return f"{panel_name or 'نامشخص'} (کد {config.panel_id})"


def referral_settings_message(config: ReferralConfig, panel_name: str | None, total_rewards: int) -> str:
    volume = f"{config.volume_gb:g} گیگ" if config.volume_gb else "تنظیم نشده"
    days = f"{config.days} روز" if config.days else "تنظیم نشده"
    limit = "نامحدود" if config.unlimited_rewards else f"{config.max_rewards} عدد"
    return (
        "**👥 تنظیمات زیرمجموعه‌گیری**\n\n"
        "کاربران با لینک اختصاصی خودشان دیگران را دعوت می‌کنند و بعد از رسیدن به تعداد تعیین‌شده، کانفیگ رایگان می‌گیرند.\n\n"
        f"**وضعیت:** {'🟢 فعال' if config.enabled else '🔴 غیرفعال'}\n"
        f"**تعداد زیرمجموعه لازم:** `{config.required_invites}` نفر\n"
        f"**پنل ساخت کانفیگ:** `{_panel_label(config, panel_name)}`\n"
        f"**حجم کانفیگ:** `{volume}`\n"
        f"**مدت کانفیگ:** `{days}`\n"
        f"**سقف دریافت هر کاربر:** `{limit}`\n"
        f"**کل کانفیگ‌های رایگان صادرشده:** `{total_rewards}`\n\n"
        "💡 اگر حجم یا مدت `0` باشد، از تنظیمات تست همان پنل استفاده می‌شود."
    )
