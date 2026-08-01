"""Text templates for the user referral flow."""

from __future__ import annotations

from app.services.referral import ReferralStatus
from app.utils.formatting.conversions import convert_storage

REFERRAL_DISABLED = "😢 زیرمجموعه‌گیری از سمت ادمین غیرفعال شده است."
REFERRAL_PANEL_MISSING = "⛔️ پنل ساخت کانفیگ رایگان هنوز توسط ادمین تنظیم نشده است."
CLAIM_NOT_ELIGIBLE = "هنوز به تعداد زیرمجموعه لازم نرسیده‌اید."
CLAIM_LIMIT_REACHED = "شما سقف دریافت کانفیگ رایگان را استفاده کرده‌اید."
CLAIM_IN_PROGRESS = "⏳ در حال ساخت کانفیگ رایگان شما..."
CLAIM_FAILED = "⛔️ ساخت کانفیگ رایگان انجام نشد. لطفاً بعداً دوباره تلاش کنید."
SHARE_TEXT = "با این لینک وارد ربات شو و سرویس پرسرعت بگیر 🚀"


def referral_page(status: ReferralStatus, link: str) -> str:
    config = status.config
    reward_line = f"{convert_storage(config.volume_gb)} · {config.days} روز" if config.volume_gb else "نامشخص"
    limit_line = "نامحدود" if config.unlimited_rewards else f"{config.max_rewards} عدد"

    if status.claimable > 0:
        progress = f"✅ **{status.claimable}** کانفیگ رایگان آماده دریافت است!"
    elif status.reward_limit_reached:
        progress = "🏁 سقف دریافت کانفیگ رایگان شما تکمیل شده است."
    else:
        progress = f"⏳ تا کانفیگ رایگان بعدی: **{status.remaining_to_next}** نفر دیگر"

    return (
        "**👥 زیرمجموعه‌گیری و کانفیگ رایگان**\n\n"
        "دوستانت رو با لینک اختصاصی زیر دعوت کن؛ هر کسی که با لینک تو وارد ربات بشه برای تو حساب می‌شود.\n\n"
        f"**🔗 لینک اختصاصی شما:**\n`{link}`\n\n"
        f"**👥 تعداد زیرمجموعه‌ها:** `{status.invites:,}`\n"
        f"**🎯 برای هر کانفیگ رایگان:** `{config.required_invites}` نفر\n"
        f"**🎁 جایزه هر مرحله:** `{reward_line}`\n"
        f"**📦 سقف دریافت:** `{limit_line}`\n"
        f"**✅ دریافت‌شده:** `{status.claimed}`\n\n"
        f"{progress}"
    )


def reward_message(reward, creation_time_text: str) -> str:
    single_links_section = (
        f"**🔗 لینک‌های تکی انتخاب‌شده:**\n{reward.single_config_links_text}\n" if reward.single_config_links_text else ""
    )
    return (
        f"**🎉 کانفیگ رایگان زیرمجموعه‌گیری شما در {creation_time_text} ساخته شد!**\n"
        f"**🌐 نام پنل:** {reward.panel_name}\n"
        f"**#️⃣ کد سرویس(در ربات):** `{reward.service_code}`\n"
        f"**🔷 اسم کانفیگ:** `{reward.username}`\n"
        f"**📥 حجم:** {convert_storage(reward.volume_gb)}\n"
        f"**⏰ مدت زمان:** {reward.days} روز\n"
        f"**🔗 لینک اختصاصی شما:**\n\n"
        f"{reward.subscription_links_text}\n"
        f"{single_links_section}"
    )


def reward_short_caption(reward) -> str:
    return (
        f"**🎉 کانفیگ رایگان شما ساخته شد** (#{reward.service_code})\n"
        f"**🔷 اسم کانفیگ:** `{reward.username}`\n"
        f"🔗 `{reward.primary_subscription_url}`"
    )


def new_referral_notification(status: ReferralStatus) -> str:
    if status.claimable > 0:
        tail = "🎁 یک کانفیگ رایگان برای شما آماده شد! از منوی زیرمجموعه‌گیری دریافت کنید."
    elif status.reward_limit_reached:
        tail = "🏁 سقف دریافت کانفیگ رایگان شما تکمیل شده است."
    else:
        tail = f"⏳ تا کانفیگ رایگان بعدی: **{status.remaining_to_next}** نفر دیگر"
    return f"**👥 یک زیرمجموعه جدید برای شما ثبت شد!**\n\n**تعداد زیرمجموعه‌ها:** `{status.invites:,}`\n{tail}"


def reward_log_message(user_id: int, full_name: str, username: str, reward) -> str:
    from app.utils.formatting.dates import Time_Date

    return (
        "📢 ** دریافت کانفیگ رایگان زیرمجموعه‌گیری **\n\n"
        "**👤 اطلاعات کاربر:**\n"
        f"**📝 نام:** {full_name}\n"
        f"**#⃣ آیدی کاربر:** `{user_id}` | [پروفایل کاربر](tg://user?id={user_id})\n"
        f"**📱 یوزرنیم:** @{username}\n\n"
        "**📦 اطلاعات کانفیگ:**\n"
        f"**📥 حجم:** {convert_storage(reward.volume_gb)}\n"
        f"**⏰ زمان:** {reward.days} روز\n"
        f"**👥 زیرمجموعه‌های کاربر:** {reward.status.invites}\n\n"
        f"**📅 تاریخ (میلادی):** `{Time_Date()['mf']}`\n"
        f"**📅 تاریخ (شمسی):** `{Time_Date()['jf']}`\n"
        f"**🎫 کد سرویس:** `{reward.service_code}`\n"
        f"**🔷 اسم کانفیگ:** `{reward.username}`\n"
        f"**🎫 کد پنل:** `{reward.panel_code}`\n"
        f"**🌐 نام پنل:** `{reward.panel_name}`\n"
        f"**🔗 لینک کانفیگ:**\n{reward.subscription_links_text}"
    )
