"""Referral (invite friends → free config) domain services."""

from app.services.referral.rewards import ReferralReward, ReferralRewardError, issue_referral_reward
from app.services.referral.settings import (
    ReferralConfig,
    ReferralStatus,
    build_referral_link,
    get_referral_config,
    get_referral_status,
    parse_referral_start_param,
    referral_start_param,
)
from app.services.referral.tracking import apply_pending_referral, store_pending_referral

__all__ = [
    "ReferralConfig",
    "ReferralReward",
    "ReferralRewardError",
    "ReferralStatus",
    "apply_pending_referral",
    "build_referral_link",
    "get_referral_config",
    "get_referral_status",
    "issue_referral_reward",
    "parse_referral_start_param",
    "referral_start_param",
    "store_pending_referral",
]
