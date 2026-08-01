"""Callback handlers for the user referral flow."""

from __future__ import annotations

import contextlib

from telethon import events
from telethon.errors.rpcerrorlist import MessageNotModifiedError

from app.services.referral import get_referral_config, get_referral_status
from app.telegram.shared.guards.channel_gate import ensure_channel_membership
from app.telegram.shared.utils.maintenance import bot_is_offline
from app.telegram.state import get_step
from app.telegram.user.referral import helpers, texts


async def _refresh_page(event: events.CallbackQuery.Event) -> None:
    message, buttons = await helpers.build_referral_page(event.sender_id)
    with contextlib.suppress(MessageNotModifiedError):
        await event.edit(message, buttons=buttons)


@bot_is_offline
async def referral_callback_handler(event: events.CallbackQuery.Event):
    if await get_step(event.sender_id) == "ban":
        return
    if not await ensure_channel_membership(event, is_callback=True):
        return

    config = await get_referral_config()
    if not config.enabled:
        await event.answer(texts.REFERRAL_DISABLED, alert=True)
        return

    data = event.data.decode("utf-8")
    if data == "referral_refresh":
        await _refresh_page(event)
        await event.answer()
        return

    status = await get_referral_status(event.sender_id, config)
    if status.reward_limit_reached:
        await event.answer(texts.CLAIM_LIMIT_REACHED, alert=True)
        await _refresh_page(event)
        return
    if status.claimable <= 0:
        await event.answer(texts.CLAIM_NOT_ELIGIBLE, alert=True)
        await _refresh_page(event)
        return
    if not config.panel_id:
        await event.answer(texts.REFERRAL_PANEL_MISSING, alert=True)
        return

    await event.answer(texts.CLAIM_IN_PROGRESS)
    await helpers.deliver_referral_reward(event, event.sender_id)
    await _refresh_page(event)


def register(client):
    client.add_event_handler(
        referral_callback_handler,
        events.CallbackQuery(pattern=rb"^referral_(claim|refresh)$"),
    )
