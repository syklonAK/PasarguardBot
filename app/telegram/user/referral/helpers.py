"""Shared helpers for the user referral flow."""

from __future__ import annotations

import time

from app import Kenzo
from app.logger import LogType, get_logger
from app.services.referral import ReferralRewardError, get_referral_config, get_referral_status, issue_referral_reward
from app.services.referral.settings import build_referral_link
from app.telegram.shared.url_presets import get_bot_username
from app.telegram.shared.utils.logging import send_log_message
from app.telegram.shared.utils.media import respond_with_photo_and_text
from app.telegram.user.referral import keyboards, texts
from app.utils.media.qrcode import create_qr_code

logger = get_logger(__name__)


async def build_referral_page(user_id: int) -> tuple[str, list[list]]:
    config = await get_referral_config()
    status = await get_referral_status(user_id, config)
    link = build_referral_link(await get_bot_username(Kenzo), user_id)
    return texts.referral_page(status, link), keyboards.referral_page_buttons(status, link)


def _format_creation_time(elapsed: float) -> str:
    if elapsed < 1:
        return f"{elapsed * 1000:.0f} میلی‌ثانیه"
    return f"{elapsed:.2f} ثانیه"


async def deliver_referral_reward(event, user_id: int) -> bool:
    """Create and send the free config. Returns False when the reward was rejected."""
    start_time = time.time()
    try:
        reward = await issue_referral_reward(user_id)
    except ReferralRewardError as exc:
        await event.respond(f"⛔️ {exc}")
        return False
    except Exception as exc:
        logger.error("Referral reward failed for %s: %s", user_id, exc)
        await event.respond(texts.CLAIM_FAILED)
        return False

    qr_file = create_qr_code(text=reward.primary_subscription_url, filename=f"{reward.service_code}.png")
    await respond_with_photo_and_text(
        event,
        file=qr_file,
        text=texts.reward_message(reward, _format_creation_time(time.time() - start_time)),
        short_caption=texts.reward_short_caption(reward),
        buttons=keyboards.reward_buttons(reward.primary_subscription_url),
    )

    try:
        telegram_user = await Kenzo.get_entity(user_id)
        full_name = f"{telegram_user.first_name or 'نامشخص'} {telegram_user.last_name or ''}".strip()
        username = telegram_user.username or "ندارد"
    except Exception:
        full_name, username = "نامشخص", "ندارد"

    await send_log_message(LogType.OTHER, message=texts.reward_log_message(user_id, full_name, username, reward))
    return True


async def notify_referrer(referrer_id: int) -> None:
    """Tell the referrer that a new invite was counted."""
    config = await get_referral_config()
    if not config.enabled:
        return
    status = await get_referral_status(referrer_id, config)
    try:
        await Kenzo.send_message(entity=referrer_id, message=texts.new_referral_notification(status))
    except Exception as exc:
        logger.debug("Could not notify referrer %s: %s", referrer_id, exc)
