"""Message handlers for the referral menu (/start referral deep link, menu button)."""

from __future__ import annotations

from telethon import events
from telethon.tl.custom import Message

from app.db.crud.keyboards import get_button_text
from app.services.referral import get_referral_config
from app.telegram.keyboards.common import is_keyboard_config_step
from app.telegram.keyboards.home import bhome_buttons
from app.telegram.shared.guards.channel_gate import ensure_channel_membership, extract_start_param
from app.telegram.shared.utils.maintenance import bot_is_offline
from app.telegram.state import get_step
from app.telegram.user.referral import helpers, texts
from app.telegram.user.referral.states import REFERRAL_MENU_ALIASES, REFERRAL_START_PARAMS
from app.telegram.user.start.helpers import get_user_lang


async def referral_menu_filter(event: Message) -> bool:
    if event.is_channel or not event.is_private:
        return False
    if await get_step(event.sender_id) == "ban":
        return False
    if is_keyboard_config_step(await get_step(event.sender_id)):
        return False

    param = extract_start_param(event)
    if param and param.lower() in REFERRAL_START_PARAMS:
        return True

    msg = event.message.text or event.message.message or ""
    if not msg:
        return False
    menu_text = await get_button_text("bt.menu_referral", "👥 زیرمجموعه گیری")
    return msg in REFERRAL_MENU_ALIASES | {menu_text}


@bot_is_offline
async def referral_menu_handler(event: Message):
    if not await ensure_channel_membership(event):
        raise events.StopPropagation

    user_id = event.sender_id
    config = await get_referral_config()
    if not config.enabled:
        lang = await get_user_lang(user_id)
        await event.respond(texts.REFERRAL_DISABLED, buttons=await bhome_buttons(user_id, lang))
        raise events.StopPropagation

    message, buttons = await helpers.build_referral_page(user_id)
    await event.respond(message, buttons=buttons)
    raise events.StopPropagation


def register(client):
    client.add_event_handler(
        referral_menu_handler,
        events.NewMessage(incoming=True, func=referral_menu_filter),
    )
