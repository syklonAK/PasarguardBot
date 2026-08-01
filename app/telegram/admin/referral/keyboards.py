"""Keyboard builders for the admin referral settings flow."""

from __future__ import annotations

from telethon import Button

from app.services.referral import ReferralConfig


def referral_settings_buttons(config: ReferralConfig) -> list[list]:
    toggle_label = "🟢 زیرمجموعه‌گیری فعال است" if config.enabled else "🔴 زیرمجموعه‌گیری غیرفعال است"
    return [
        [Button.inline(toggle_label, data="referral_admin_toggle")],
        [Button.inline("👥 تعداد زیرمجموعه لازم", data="referral_admin_set_required")],
        [Button.inline("🌐 انتخاب پنل کانفیگ رایگان", data="referral_admin_panels")],
        [
            Button.inline("📥 حجم کانفیگ", data="referral_admin_set_volume"),
            Button.inline("⏰ مدت کانفیگ", data="referral_admin_set_days"),
        ],
        [Button.inline("📦 سقف دریافت هر کاربر", data="referral_admin_set_max")],
        [Button.inline("🔙 بازگشت به پنل", data="back_to_panel")],
    ]


def panel_select_buttons(panels, selected_code: int) -> list[list]:
    rows = [
        [
            Button.inline(
                f"{'✅ ' if panel.code == selected_code else ''}{panel.name} · #{panel.code}",
                data=f"referral_admin_panel:{panel.code}",
            )
        ]
        for panel in panels
    ]
    rows.append([Button.inline("🔙 بازگشت", data="referral_admin_menu")])
    return rows


def back_to_referral_menu_row() -> list[list]:
    return [[Button.inline("🔙 بازگشت", data="referral_admin_menu")]]
