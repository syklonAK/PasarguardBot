"""Referral configuration resolution and progress calculation."""

from __future__ import annotations

from dataclasses import dataclass

from app.db.crud.panels import PanelsManager
from app.db.crud.referral_rewards import ReferralRewardCRUD
from app.db.crud.settings import SettingsManager
from app.db.crud.user import UserCRUD
from app.services.panels.settings import panel_test_duration_days, panel_test_volume_gb

REFERRAL_START_PREFIX = "ref_"


@dataclass(frozen=True)
class ReferralConfig:
    enabled: bool
    required_invites: int
    panel_id: int
    volume_gb: float
    days: int
    max_rewards: int

    @property
    def unlimited_rewards(self) -> bool:
        return self.max_rewards <= 0


@dataclass(frozen=True)
class ReferralStatus:
    config: ReferralConfig
    invites: int
    claimed: int
    claimable: int
    remaining_to_next: int

    @property
    def reward_limit_reached(self) -> bool:
        return not self.config.unlimited_rewards and self.claimed >= self.config.max_rewards


def referral_start_param(user_id: int) -> str:
    return f"{REFERRAL_START_PREFIX}{user_id}"


def build_referral_link(bot_username: str, user_id: int) -> str:
    return f"https://t.me/{bot_username}?start={referral_start_param(user_id)}"


def parse_referral_start_param(param: str | None) -> int | None:
    """Return the referrer id from a ``ref_<id>`` deep-link payload."""
    if not param:
        return None
    value = param.strip().lower()
    if not value.startswith(REFERRAL_START_PREFIX):
        return None
    referrer = value.removeprefix(REFERRAL_START_PREFIX)
    return int(referrer) if referrer.isdigit() else None


async def get_referral_config(settings=None) -> ReferralConfig:
    """Resolve referral settings, falling back to the reward panel test values."""
    if settings is None:
        settings = await SettingsManager().get_settings()

    if settings is None:
        return ReferralConfig(False, 0, 0, 0.0, 0, 0)

    panel_id = int(getattr(settings, "referral_panel_id", 0) or 0) or int(getattr(settings, "test_panel_id", 0) or 0)
    volume_gb = float(getattr(settings, "referral_volume_gb", 0) or 0)
    days = int(getattr(settings, "referral_days", 0) or 0)

    if panel_id and (not volume_gb or not days):
        panel = await PanelsManager().get_panel_by_code(code=panel_id)
        if panel:
            volume_gb = volume_gb or float(panel_test_volume_gb(panel))
            days = days or int(panel_test_duration_days(panel))

    return ReferralConfig(
        enabled=bool(getattr(settings, "referral_mode", False)),
        required_invites=max(1, int(getattr(settings, "referral_required_invites", 1) or 1)),
        panel_id=panel_id,
        volume_gb=volume_gb,
        days=days,
        max_rewards=int(getattr(settings, "referral_max_rewards", 0) or 0),
    )


async def get_referral_status(user_id: int, config: ReferralConfig | None = None) -> ReferralStatus:
    if config is None:
        config = await get_referral_config()

    user = await UserCRUD().read_user(user_id)
    invites = int(getattr(user, "invite", 0) or 0) if user else 0
    claimed = await ReferralRewardCRUD().count_user_rewards(user_id)

    earned = invites // config.required_invites
    if not config.unlimited_rewards:
        earned = min(earned, config.max_rewards)
    claimable = max(0, earned - claimed)
    remaining_to_next = config.required_invites - (invites % config.required_invites)

    return ReferralStatus(
        config=config,
        invites=invites,
        claimed=claimed,
        claimable=claimable,
        remaining_to_next=remaining_to_next,
    )
