"""Callback handlers for the admin referral settings flow."""

from __future__ import annotations

import contextlib

from telethon import events
from telethon.errors.rpcerrorlist import MessageNotModifiedError

from app.db.crud.panels import PanelsManager
from app.db.crud.settings import SettingsManager
from app.services.referral import get_referral_config
from app.telegram.admin.referral import helpers, keyboards, states, texts
from app.telegram.state import set_step
from config import ADMIN_ID

_PROMPT_BY_CALLBACK = {
    "referral_admin_set_required": (states.SET_REQUIRED_INVITES_STEP, texts.REQUIRED_INVITES_PROMPT),
    "referral_admin_set_volume": (states.SET_VOLUME_STEP, texts.VOLUME_PROMPT),
    "referral_admin_set_days": (states.SET_DAYS_STEP, texts.DAYS_PROMPT),
    "referral_admin_set_max": (states.SET_MAX_REWARDS_STEP, texts.MAX_REWARDS_PROMPT),
}


def referral_admin_callback_filter(event: events.CallbackQuery.Event) -> bool:
    if event.sender_id not in ADMIN_ID:
        return False
    return event.data.decode("utf-8").startswith("referral_admin")


async def _show_menu(event: events.CallbackQuery.Event) -> None:
    message, buttons = await helpers.build_referral_settings_view()
    with contextlib.suppress(MessageNotModifiedError):
        await event.edit(message, buttons=buttons)


async def referral_admin_callback_handler(event: events.CallbackQuery.Event):
    data = event.data.decode("utf-8")

    if data == "referral_admin_menu":
        await set_step(event.sender_id, states.REFERRAL_MENU_STEP)
        await _show_menu(event)
        return

    if data == "referral_admin_toggle":
        settings = await SettingsManager().get_settings()
        if not settings:
            await event.answer("تنظیمات ربات پیدا نشد.", alert=True)
            return
        config = await get_referral_config(settings)
        await SettingsManager().update_setting(settings.id, referral_mode=not config.enabled)
        await event.answer("✅ وضعیت زیرمجموعه‌گیری تغییر کرد.")
        await _show_menu(event)
        return

    if data == "referral_admin_panels":
        panels = await PanelsManager().get_all_panels()
        if not panels:
            await event.answer(texts.PANEL_LIST_EMPTY, alert=True)
            return
        config = await get_referral_config()
        await event.edit(
            "🌐 پنل ساخت کانفیگ رایگان زیرمجموعه‌گیری را انتخاب کنید:",
            buttons=keyboards.panel_select_buttons(panels, config.panel_id),
        )
        return

    if data.startswith("referral_admin_panel:"):
        panel_code = int(data.split(":")[1])
        panel = await PanelsManager().get_panel_by_code(code=panel_code)
        if not panel:
            await event.answer("❌ پنل یافت نشد!", alert=True)
            return
        settings = await SettingsManager().get_settings()
        await SettingsManager().update_setting(settings.id, referral_panel_id=panel_code)
        await event.answer(f"✅ پنل «{panel.name}» انتخاب شد.")
        await _show_menu(event)
        return

    prompt = _PROMPT_BY_CALLBACK.get(data)
    if prompt:
        step, message = prompt
        await set_step(event.sender_id, step)
        await event.edit(message, buttons=keyboards.back_to_referral_menu_row())
        await event.answer()


def register(client):
    client.add_event_handler(
        referral_admin_callback_handler,
        events.CallbackQuery(func=referral_admin_callback_filter),
    )
