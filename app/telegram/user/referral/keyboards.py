"""Keyboard builders for the user referral flow."""

from __future__ import annotations

from urllib.parse import quote

from telethon import Button
from telethon.tl.types import KeyboardButtonCopy, KeyboardButtonRow, KeyboardButtonWebView, ReplyInlineMarkup

from app.services.referral import ReferralStatus
from app.telegram.user.referral import texts


def referral_page_buttons(status: ReferralStatus, link: str) -> list[list]:
    rows: list[list] = []
    if status.claimable > 0:
        rows.append([Button.inline("🎁 دریافت کانفیگ رایگان", data="referral_claim")])
    rows.append(
        [
            Button.url(
                "📤 ارسال لینک برای دوستان",
                url=f"https://t.me/share/url?url={quote(link, safe='')}&text={quote(texts.SHARE_TEXT, safe='')}",
            )
        ]
    )
    rows.append([Button.inline("🔄 بروزرسانی", data="referral_refresh")])
    return rows


def reward_buttons(primary_subscription_url: str) -> ReplyInlineMarkup:
    return ReplyInlineMarkup(
        [
            KeyboardButtonRow([KeyboardButtonWebView("برای مشاهده اطلاعات بیشتر کلیک کنید", primary_subscription_url)]),
            KeyboardButtonRow([KeyboardButtonCopy("برای کپی لینک کلیک کنید", primary_subscription_url)]),
        ]
    )
