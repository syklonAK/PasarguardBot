"""Creation of the free config granted for reaching the referral threshold."""

from __future__ import annotations

import random
from dataclasses import dataclass

from pasarguard import PasarguardAPI, UserCreate
from pasarguard.enums import UserDataLimitResetStrategy

from app.db.crud.panels import PanelsManager
from app.db.crud.referral_rewards import ReferralRewardCRUD
from app.db.crud.services import ServiceCRUD
from app.logger import get_logger
from app.services.panels.auth import fetch_panel_groups_with_auth
from app.services.panels.config_links import get_selected_single_config_links_text
from app.services.panels.groups import resolve_panel_group_ids
from app.services.referral.settings import ReferralStatus, get_referral_status
from app.services.subscriptions.links import format_subscription_links_for_message
from app.telegram.state.lock import acquire_user_lock, release_user_lock
from app.utils.formatting.conversions import day_to_timestamp, gigabytes_to_bytes
from app.utils.formatting.dates import Time_Date

logger = get_logger(__name__)

CLAIM_LOCK_NAME = "referral_claim"


class ReferralRewardError(Exception):
    """Raised when a referral reward cannot be granted."""


@dataclass(frozen=True)
class ReferralReward:
    service_code: int
    username: str
    panel_name: str
    panel_code: int
    volume_gb: float
    days: int
    subscription_links_text: str
    primary_subscription_url: str
    single_config_links_text: str
    status: ReferralStatus


async def issue_referral_reward(user_id: int) -> ReferralReward:
    """Create the reward config on the panel and persist service + reward rows."""
    if not await acquire_user_lock(user_id, CLAIM_LOCK_NAME):
        raise ReferralRewardError("درخواست قبلی شما در حال پردازش است، چند لحظه صبر کنید.")
    try:
        return await _issue_referral_reward(user_id)
    finally:
        await release_user_lock(user_id, CLAIM_LOCK_NAME)


async def _issue_referral_reward(user_id: int) -> ReferralReward:
    status = await get_referral_status(user_id)
    config = status.config

    if not config.enabled:
        raise ReferralRewardError("سیستم زیرمجموعه‌گیری از سمت ادمین غیرفعال است.")
    if not config.panel_id:
        raise ReferralRewardError("پنل ساخت کانفیگ رایگان تنظیم نشده است.")
    if status.claimable <= 0:
        raise ReferralRewardError("هنوز به تعداد زیرمجموعه لازم نرسیده‌اید.")
    if not config.volume_gb or not config.days:
        raise ReferralRewardError("حجم یا مدت کانفیگ رایگان تنظیم نشده است.")

    panel = await PanelsManager().get_panel_by_code(code=config.panel_id)
    if not panel:
        raise ReferralRewardError("پنل تنظیم‌شده برای جایزه پیدا نشد.")

    reward_crud = ReferralRewardCRUD()
    invites_used = config.required_invites * (status.claimed + 1)
    reward_id = await reward_crud.reserve_reward(
        user_id=user_id,
        invites_used=invites_used,
        created_at=Time_Date()["stamp"],
    )
    if reward_id is None:
        raise ReferralRewardError("این جایزه قبلاً برای شما ثبت شده است.")

    try:
        return await _build_reward_config(user_id, panel, config, reward_id)
    except Exception:
        await reward_crud.delete_reward(reward_id)
        raise


async def _build_reward_config(user_id: int, panel, config, reward_id: int) -> ReferralReward:
    service_code = random.randint(10000, 9999999)
    username = f"ref_{service_code}"
    groups_resp = await fetch_panel_groups_with_auth(panel)
    group_ids = resolve_panel_group_ids(panel, groups_resp)

    new_user = UserCreate(
        username=username,
        group_ids=group_ids,
        data_limit=gigabytes_to_bytes(float(config.volume_gb)),
        expire=day_to_timestamp(int(config.days)),
        note=f"{user_id}\nreferral",
        data_limit_reset_strategy=UserDataLimitResetStrategy.NO_RESET,
    )
    added_user = await PasarguardAPI(panel.base_url).add_user(user=new_user, token=panel.cookie)

    subscription_url = added_user.subscription_url
    subscription_url = (
        subscription_url if subscription_url.startswith("http") else f"{panel.base_url}{subscription_url}"
    )
    subscription_links_text, primary_subscription_url = format_subscription_links_for_message(
        panel,
        subscription_url,
        main_label="🔗 لینک اختصاصی",
        tunnel_label="🌐 لینک تانل اختصاصی",
    )
    single_config_links_text = await get_selected_single_config_links_text(panel, getattr(added_user, "id", None))

    await ServiceCRUD().create_service(
        code=service_code,
        username=username,
        enable=1,
        in_panel=panel.code,
        panel_userid=getattr(added_user, "id", None),
        id=user_id,
        package_size=gigabytes_to_bytes(float(config.volume_gb)),
        createtime=Time_Date()["stamp"],
        expiration_time=day_to_timestamp(int(config.days)),
        is_test=True,
    )
    await ReferralRewardCRUD().set_reward_service(reward_id, service_code)
    logger.info("Referral reward granted to %s (service %s)", user_id, service_code)

    return ReferralReward(
        service_code=service_code,
        username=username,
        panel_name=panel.name,
        panel_code=panel.code,
        volume_gb=float(config.volume_gb),
        days=int(config.days),
        subscription_links_text=subscription_links_text,
        primary_subscription_url=primary_subscription_url,
        single_config_links_text=single_config_links_text,
        status=await get_referral_status(user_id),
    )
