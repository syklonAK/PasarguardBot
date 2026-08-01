"""State constants for the admin referral settings flow."""

REFERRAL_MENU_TRIGGER = "👥 مدیریت زیرمجموعه گیری"
REFERRAL_MENU_STEP = "referral_settings"

SET_REQUIRED_INVITES_STEP = "referral_set_required_invites"
SET_VOLUME_STEP = "referral_set_volume"
SET_DAYS_STEP = "referral_set_days"
SET_MAX_REWARDS_STEP = "referral_set_max_rewards"

REFERRAL_INPUT_STEPS = frozenset(
    {
        SET_REQUIRED_INVITES_STEP,
        SET_VOLUME_STEP,
        SET_DAYS_STEP,
        SET_MAX_REWARDS_STEP,
    }
)

SETTING_KEY_BY_STEP = {
    SET_REQUIRED_INVITES_STEP: "referral_required_invites",
    SET_VOLUME_STEP: "referral_volume_gb",
    SET_DAYS_STEP: "referral_days",
    SET_MAX_REWARDS_STEP: "referral_max_rewards",
}
