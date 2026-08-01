"""Shared helpers for the admin referral settings flow."""

from __future__ import annotations

from app.db.crud.panels import PanelsManager
from app.db.crud.referral_rewards import ReferralRewardCRUD
from app.services.referral import get_referral_config
from app.telegram.admin.referral import keyboards, texts


async def build_referral_settings_view() -> tuple[str, list[list]]:
    config = await get_referral_config()
    panel = await PanelsManager().get_panel_by_code(code=config.panel_id) if config.panel_id else None
    total_rewards = await ReferralRewardCRUD().count_all_rewards()
    message = texts.referral_settings_message(config, panel.name if panel else None, total_rewards)
    return message, keyboards.referral_settings_buttons(config)
