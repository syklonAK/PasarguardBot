"""Message handlers for the admin referral settings flow."""

from __future__ import annotations

from telethon import events
from telethon.tl.custom import Message

from app import Kenzo
from app.db.crud.settings import SettingsManager
from app.telegram.admin.referral import helpers, states, texts
from app.telegram.state import get_step, set_step
from config import ADMIN_ID


def _parse_number(raw: str) -> float | None:
    value = (raw or "").strip().replace("٫", ".").replace(",", "")
    try:
        return float(value)
    except ValueError:
        return None


async def _send_menu(user_id: int) -> None:
    await set_step(user_id=user_id, step=states.REFERRAL_MENU_STEP)
    message, buttons = await helpers.build_referral_settings_view()
    await Kenzo.send_message(entity=user_id, message=message, buttons=buttons)


async def message_handler_admin_referral(event: Message):
    msg = event.message.text
    user_id = event.sender_id

    if msg == states.REFERRAL_MENU_TRIGGER:
        await _send_menu(user_id)
        return

    step = await get_step(user_id)
    if step not in states.REFERRAL_INPUT_STEPS or not msg:
        return

    number = _parse_number(msg)
    if number is None:
        await event.respond(texts.NUMERIC_ONLY)
        return
    if number < 0 or (step == states.SET_REQUIRED_INVITES_STEP and number < 1):
        await event.respond(texts.POSITIVE_NUMBER_ONLY)
        return

    setting_key = states.SETTING_KEY_BY_STEP[step]
    value = number if setting_key == "referral_volume_gb" else int(number)
    settings = await SettingsManager().get_settings()
    await SettingsManager().update_setting(settings.id, **{setting_key: value})

    await event.respond(texts.SAVED)
    await _send_menu(user_id)


def register(client):
    client.add_event_handler(
        message_handler_admin_referral,
        events.NewMessage(incoming=True, from_users=ADMIN_ID),
    )
