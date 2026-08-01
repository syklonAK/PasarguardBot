"""Pending referral bookkeeping between /start and a passed channel gate."""

from __future__ import annotations

from app.db.crud.user import UserCRUD
from app.logger import get_logger
from app.telegram.state import delete_data, get_data, set_data

PENDING_REFERRAL_KEY = "pending_referral"

logger = get_logger(__name__)


async def store_pending_referral(user_id: int, referrer_id: int) -> None:
    """Remember the referrer until the invited user passes the channel gate."""
    if referrer_id == user_id:
        return
    await set_data(user_id, PENDING_REFERRAL_KEY, referrer_id)


async def apply_pending_referral(user_id: int) -> int | None:
    """Register the stored referrer for this user. Returns the referrer id when counted."""
    raw = await get_data(user_id, PENDING_REFERRAL_KEY)
    if raw is None or raw == "":
        return None

    referrer_id = int(raw) if str(raw).isdigit() else None
    await delete_data(user_id, PENDING_REFERRAL_KEY)
    if not referrer_id or referrer_id == user_id:
        return None

    registered, message = await UserCRUD().update_ref(user_id, referrer_id)
    if not registered:
        logger.info("Referral %s → %s not registered: %s", referrer_id, user_id, message)
        return None

    logger.info("Referral registered: %s invited %s", referrer_id, user_id)
    return referrer_id
